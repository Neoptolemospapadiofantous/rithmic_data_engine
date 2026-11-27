/*  test_executor_guards.cpp — the three executor guards added 2026-11-04 after the prop dry-run scorecard
    (scripts/prop_scorecard.sh, CHANGES.md 2026-11-04):

      1. pg feed: a FAILED FIRST CONNECT is retried with backoff like a lost connection, alerts once on a long wait,
         and a feed that never delivered a tick goes STALE on the same timeout as one that stopped
         (src/execution/pg_feed_health.hpp — the policy nq_executor runs, DB-free here);
      2. VIX: the close date is carried and a close older than the last completed session is flagged STALE
         (src/paper/vix_regime.hpp — shared by the executor and the paper runner), and a changed file is re-read;
      3. day guard: realised today + the OPEN leg trips daily_loss_flatten / daily_profit_cap
         (src/execution/day_guard.hpp — the executor's own number, the only one a dry run has).

    Standalone: no DB, no Rithmic, no test framework.  */
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#include <vector>

#include "../../src/execution/pg_feed_health.hpp"
#include "../../src/execution/day_guard.hpp"
#include "../../src/paper/vix_regime.hpp"

static int tests_run = 0, tests_failed = 0;
#define TEST(name) void test_##name()
#define RUN(name) do { ++tests_run; \
    try { test_##name(); std::cout << "PASS " #name "\n"; } \
    catch (std::exception& e) { ++tests_failed; std::cout << "FAIL " #name ": " << e.what() << "\n"; } } while (0)
#define ASSERT(c) do { if (!(c)) throw std::runtime_error("Assert failed: " #c); } while (0)
#define ASSERT_EQ(a, b) do { if ((a) != (b)) throw std::runtime_error("ASSERT_EQ failed: " #a " != " #b); } while (0)
#define ASSERT_NEAR(a, b, e) do { if (std::abs((a) - (b)) > (e)) throw std::runtime_error("ASSERT_NEAR failed: " #a " vs " #b); } while (0)

using pgfeed::Backoff;
using pgfeed::FeedHealth;
using pgfeed::WaitResult;

// ── 1. pg feed ───────────────────────────────────────────────────────────────
TEST(backoff_doubles_and_caps) {
    Backoff b;
    std::vector<int> got;
    for (int i = 0; i < 7; ++i) got.push_back(b.next());
    ASSERT((got == std::vector<int>{5, 10, 20, 40, 60, 60, 60}));
    b.reset();
    ASSERT_EQ(b.next(), 5);
}

// The 10-26/10-28 incident: Postgres "starting up" at boot. First connects fail, then it comes up → Connected,
// having slept the backoff steps, one log line per failure, no alert (short wait).
TEST(failed_first_connect_then_success) {
    std::atomic<bool> running{true};
    int calls = 0, logs = 0, alerts = 0, slept = 0, waited = -1;
    auto probe = [&]() -> std::string {
        return ++calls <= 3 ? "FATAL:  the database system is starting up" : "";
    };
    const auto r = pgfeed::wait_for_connection(probe, [&](int s) { slept += s; },
        [&](int, int, const std::string& e) { ++logs; ASSERT(e.find("starting up") != std::string::npos); },
        [&](int) { ++alerts; }, 900, 120, running, &waited);
    ASSERT(r == WaitResult::Connected);
    ASSERT_EQ(calls, 4);
    ASSERT_EQ(logs, 3);
    ASSERT_EQ(slept, 5 + 10 + 20);
    ASSERT_EQ(waited, 35);
    ASSERT_EQ(alerts, 0);
}

// A long outage: alert exactly ONCE when the wait passes alert_after_s, give up at max_wait_s (the executor then exits 3
// and systemd starts a fresh process) — never a blind process.
TEST(long_outage_alerts_once_then_gives_up) {
    std::atomic<bool> running{true};
    int alerts = 0, alert_at = -1, waited = 0;
    const auto r = pgfeed::wait_for_connection([] { return std::string("connection refused"); }, [](int) {},
        [](int, int, const std::string&) {}, [&](int w) { ++alerts; alert_at = w; }, 900, 120, running, &waited);
    ASSERT(r == WaitResult::GaveUp);
    ASSERT_EQ(alerts, 1);
    ASSERT(alert_at >= 120 && alert_at < 200);
    ASSERT_EQ(waited, 900);   // the last sleep is clamped to the budget
}

TEST(shutdown_stops_the_wait) {
    std::atomic<bool> running{true};
    int calls = 0;
    const auto r = pgfeed::wait_for_connection([&] { if (++calls == 2) running = false; return std::string("down"); },
        [](int) {}, [](int, int, const std::string&) {}, [](int) {}, 0, 0, running);
    ASSERT(r == WaitResult::Stopped);
    ASSERT_EQ(calls, 2);
}

// The silent-for-five-days bug: a feed that never delivered a tick must go stale like one that stopped.
TEST(never_started_feed_goes_stale_once) {
    FeedHealth h(1000);
    ASSERT(h.check(1010, 30, true, true) == FeedHealth::Stale::None);          // inside the timeout
    ASSERT(h.check(2000, 30, false, true) == FeedHealth::Stale::None);         // outside the session window: quiet
    ASSERT(h.check(2000, 30, true, true) == FeedHealth::Stale::NeverStarted);  // window opens: alert
    ASSERT(h.check(2060, 30, true, true) == FeedHealth::Stale::None);          // once per outage
    ASSERT(!h.fresh() && !h.ever_fresh());
}

TEST(no_db_is_reported_as_such) {
    FeedHealth h(0);
    ASSERT(h.check(100, 30, true, false) == FeedHealth::Stale::NoDb);
}

TEST(resume_then_stop_alerts_again) {
    FeedHealth h(0);
    ASSERT(h.check(100, 30, true, true) == FeedHealth::Stale::NeverStarted);
    ASSERT(h.on_rows(120));                                                    // stale → fresh: unhalt + "flowing"
    ASSERT(!h.on_rows(121));                                                   // already fresh: no second transition
    ASSERT(h.check(140, 30, true, true) == FeedHealth::Stale::None);
    ASSERT(h.check(160, 30, true, true) == FeedHealth::Stale::Silent);         // a new outage: alert again
    ASSERT_EQ(h.silence_s(160), 39);
    ASSERT(h.check(0, 0, true, true) == FeedHealth::Stale::None);              // timeout 0 = watchdog off
}

TEST(first_rows_after_start_is_a_transition) {
    FeedHealth h(0);
    ASSERT(h.on_rows(5));       // the very first poll with rows logs "ticks flowing"
    ASSERT(h.fresh() && h.ever_fresh());
}

// ── 2. VIX ───────────────────────────────────────────────────────────────────
static std::string vix_dir(const char* rows) {
    char dir[] = "/tmp/vixguardXXXXXX";
    if (!mkdtemp(dir)) throw std::runtime_error("mkdtemp");
    FILE* f = std::fopen((std::string(dir) + "/VIX_History.csv").c_str(), "w");
    std::fputs("DATE,OPEN,HIGH,LOW,CLOSE\n", f); std::fputs(rows, f); std::fclose(f);
    return dir;
}

TEST(prev_session_skips_weekends_and_holidays) {
    ASSERT_EQ(paper::VixRegime::prev_session("2026-11-03"), std::string("2026-11-02"));   // Tue → Mon
    ASSERT_EQ(paper::VixRegime::prev_session("2026-11-02"), std::string("2026-10-30"));   // Mon → Fri
    ASSERT_EQ(paper::VixRegime::prev_session("2026-11-27",                                // Fri after Thanksgiving
              [](const std::string& d) { return d == "2026-11-26"; }), std::string("2026-11-25"));
}

// The 11-03 case: the file held 10-30 as its last close; the session's prior close (11-02) was missing → STALE, and the
// close date travels with the regime so the log says which close was used. Once the file gains 11-02 it is current.
TEST(vix_stale_flag_and_reload_on_change) {
    const std::string dir = vix_dir("10/29/2026,1,1,1,17.20\n10/30/2026,1,1,1,19.42\n");
    paper::VixRegime v;
    ASSERT(v.reload_if_changed(dir));
    auto x = v.before("2026-11-03");
    ASSERT(x.known && x.date == "2026-10-30");
    ASSERT_NEAR(x.level, 19.42, 1e-9);
    ASSERT(paper::VixRegime::stale(x, paper::VixRegime::prev_session("2026-11-03")));
    // CBOE's file lands (~21:00 ET): rewrite + bump the mtime → the next check reloads and the regime is current.
    FILE* f = std::fopen((dir + "/VIX_History.csv").c_str(), "a"); std::fputs("11/02/2026,1,1,1,21.15\n", f); std::fclose(f);
    const time_t before = v.loaded_mtime();
    struct timespec ts[2]; ts[0].tv_sec = ts[1].tv_sec = before + 5; ts[0].tv_nsec = ts[1].tv_nsec = 0;
    ASSERT(utimensat(AT_FDCWD, (dir + "/VIX_History.csv").c_str(), ts, 0) == 0);
    ASSERT(v.reload_if_changed(dir));
    x = v.before("2026-11-03");
    ASSERT(x.date == "2026-11-02");
    ASSERT_NEAR(x.level, 21.15, 1e-9);
    ASSERT(!paper::VixRegime::stale(x, paper::VixRegime::prev_session("2026-11-03")));
    ASSERT(!v.reload_if_changed(dir));   // unchanged: a stat, no reload
    ASSERT(paper::VixRegime::stale(paper::VixDay{}, "2026-11-02"));   // unknown is stale too
}

// ── 3. day guard ─────────────────────────────────────────────────────────────
TEST(open_leg_usd) {
    ASSERT_NEAR(day_guard::open_leg_usd(+1, 20000, 1, 19400, 2.0), -1200.0, 1e-9);   // 1 MNQ long, −600 pts
    ASSERT_NEAR(day_guard::open_leg_usd(-1, 20000, 2, 20100, 2.0), -400.0, 1e-9);    // 2 MNQ short, +100 pts
    ASSERT_NEAR(day_guard::open_leg_usd(0, 20000, 1, 19000, 2.0), 0.0, 1e-9);        // flat
    ASSERT_NEAR(day_guard::open_leg_usd(+1, 0.0, 1, 19000, 2.0), 0.0, 1e-9);         // no entry price yet
}

// 11-02: the Monday long (no stop) went −$1,240.82 per MNQ intraday. With daily_loss_flatten −600 the OPEN leg alone trips
// it long before the $1,000 trailing drawdown; realised losses add to the open leg; off when 0.
TEST(day_guard_counts_the_open_leg) {
    using day_guard::Hit;
    const double open = day_guard::open_leg_usd(+1, 21000, 1, 21000 - 300.5, 2.0);   // −$601
    ASSERT(day_guard::check(0.0 + open, 0.0, -600.0) == Hit::LossFlatten);
    ASSERT(day_guard::check(-450.0 + day_guard::open_leg_usd(+1, 21000, 1, 20925, 2.0), 0.0, -600.0) == Hit::LossFlatten);
    ASSERT(day_guard::check(-450.0 + day_guard::open_leg_usd(+1, 21000, 1, 20930, 2.0), 0.0, -600.0) == Hit::None);
    ASSERT(day_guard::check(-5000.0, 0.0, 0.0) == Hit::None);                          // 0 = off
    ASSERT(day_guard::check(310.0, 300.0, -600.0) == Hit::ProfitCap);
    ASSERT(day_guard::check(NAN, 300.0, -600.0) == Hit::None);
}

int main() {
    RUN(backoff_doubles_and_caps);
    RUN(failed_first_connect_then_success);
    RUN(long_outage_alerts_once_then_gives_up);
    RUN(shutdown_stops_the_wait);
    RUN(never_started_feed_goes_stale_once);
    RUN(no_db_is_reported_as_such);
    RUN(resume_then_stop_alerts_again);
    RUN(first_rows_after_start_is_a_transition);
    RUN(prev_session_skips_weekends_and_holidays);
    RUN(vix_stale_flag_and_reload_on_change);
    RUN(open_leg_usd);
    RUN(day_guard_counts_the_open_leg);
    std::cout << "\n" << (tests_run - tests_failed) << "/" << tests_run << " passed\n";
    return tests_failed ? 1 : 0;
}
