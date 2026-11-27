// pg_feed_health.hpp — connection retry + feed-health state for nq_executor's Postgres tick feed
// (RITHMIC_MD_PROVIDER=pg). DB-free so the policy is unit-tested (tests/execution/test_pg_feed_health.cpp).
//
// Why (2026-11-04 prop scorecard): after the 10-26 / 10-28 reboots three pg-feed executors started while Postgres
// was "starting up", logged "[PG-FEED] WARN no DB connection — cannot read ticks" once and traded nothing for five
// days — no STALE line, no alert, because the stale watchdog only fired on a fresh → silent transition and a feed
// that never delivered a tick was never "fresh". Two rules here:
//   1. the first connection is retried with backoff exactly like a lost one (wait_for_connection);
//   2. a feed that has NEVER delivered goes stale on the same timeout as one that stopped (FeedHealth) — one alert
//      per outage, reset when ticks flow.
#pragma once
#include <algorithm>
#include <atomic>
#include <cstdint>
#include <string>

namespace pgfeed {

// Exponential backoff for a Postgres (re)connect: base, 2×base, 4×base … capped. reset() after a success.
struct Backoff {
    int base_s = 5, cap_s = 60, n = 0;
    int next() {
        int d = base_s;
        for (int i = 0; i < n && d < cap_s; ++i) d *= 2;
        ++n;
        return std::min(d, cap_s);
    }
    void reset() { n = 0; }
};

enum class WaitResult { Connected, GaveUp, Stopped };

// Retry `probe` (returns "" when connected, else the error text) with Backoff until it connects, `running` turns
// false, or `max_wait_s` has been slept (0 = forever). `sleep(s)` and `log(waited_s, attempt, err)` are injected;
// `on_long_wait(waited_s)` fires ONCE when the wait first passes `alert_after_s` (the executor sends grid-notify).
// `*waited_out` receives the seconds slept.
template <class Probe, class Sleep, class Log, class Alert>
WaitResult wait_for_connection(Probe&& probe, Sleep&& sleep, Log&& log, Alert&& on_long_wait,
                               int max_wait_s, int alert_after_s, const std::atomic<bool>& running,
                               int* waited_out = nullptr, Backoff bo = Backoff{}) {
    int waited = 0, attempt = 0;
    bool alerted = false;
    auto done = [&](WaitResult r) { if (waited_out) *waited_out = waited; return r; };
    while (running.load()) {
        ++attempt;
        const std::string err = probe();
        if (err.empty()) return done(WaitResult::Connected);
        log(waited, attempt, err);
        if (!alerted && alert_after_s > 0 && waited >= alert_after_s) { alerted = true; on_long_wait(waited); }
        if (max_wait_s > 0 && waited >= max_wait_s) return done(WaitResult::GaveUp);
        int d = bo.next();
        if (max_wait_s > 0) d = std::min(d, std::max(1, max_wait_s - waited));
        sleep(d);
        waited += d;
    }
    return done(WaitResult::Stopped);
}

// Freshness of the tick feed. One instance per executor, touched only from the io thread.
//   on_rows(now)  — ticks arrived; returns true on the stale/never → fresh transition (log + unhalt then)
//   check(...)    — once a second; returns a non-None Stale exactly once per outage (alert + halt then)
class FeedHealth {
public:
    enum class Stale { None, Silent, NeverStarted, NoDb };
    explicit FeedHealth(int64_t start_s) : last_tick_s_(start_s) {}

    bool on_rows(int64_t now_s) {
        last_tick_s_ = now_s;
        ever_ = true;
        alerted_ = false;
        const bool was = fresh_;
        fresh_ = true;
        return !was;
    }
    // `active` = inside the session window or holding a position (the executor's existing rule).
    Stale check(int64_t now_s, int timeout_s, bool active, bool db_connected) {
        if (timeout_s <= 0 || !active || alerted_) return Stale::None;
        if (now_s - last_tick_s_ < timeout_s) return Stale::None;
        alerted_ = true;
        fresh_ = false;
        if (!db_connected) return Stale::NoDb;
        return ever_ ? Stale::Silent : Stale::NeverStarted;
    }
    bool    fresh()        const { return fresh_; }
    bool    ever_fresh()   const { return ever_; }
    int64_t last_tick_s()  const { return last_tick_s_; }
    int64_t silence_s(int64_t now_s) const { return now_s - last_tick_s_; }
    static const char* describe(Stale s) {
        switch (s) {
            case Stale::Silent:       return "no tick";
            case Stale::NeverStarted: return "no tick received since start";
            case Stale::NoDb:         return "no Postgres connection";
            default:                  return "fresh";
        }
    }
private:
    int64_t last_tick_s_;
    bool fresh_ = false, ever_ = false, alerted_ = false;
};

}  // namespace pgfeed
