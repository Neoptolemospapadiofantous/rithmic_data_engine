// lp_ice_scan.cpp — research/preregistered/2026-11-10_large_prints_icebergs.md. Read-only streaming scan of NQ MBO files.
// Build: g++ -O2 -std=c++20 -Isrc research/programs/lp_ice_scan.cpp -o build-exp/lp_ice_scan -lzstd
// Usage: lp_ice_scan <mbo .dbn.zst>   → stdout, compact CSV:
//   S,<size>,<count>                         RTH (09:35-15:30 ET) aggressor-event size histogram (size capped at 2000)
//   L,<ts_us>,<side ±1>,<size>,<price>       aggressor events with size ≥ 10 in RTH
//   I,<ICE|CTL>,<det_us>,<side +1 bid / -1 ask>,<P>,<D>,<V>,<tau_ms>,<break_us or -1>
//        level from the pre-registration; break = first trade through P by ≥ 1 tick within 61 min of detection
// Aggressor event = consecutive MBO trade records with the same (clamped) timestamp and side.
#include "history/mbo_feed.hpp"
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <cmath>
#include <map>
#include <vector>

namespace {
constexpr int64_t MIN_US = 60'000'000LL;
struct EtClock {
    int64_t cached_min = INT64_MIN; int mod = -1; int ymd = 0;
    void at(int64_t ts_us) {
        int64_t m = ts_us / MIN_US;
        if (m == cached_min) return;
        cached_min = m; time_t t = (time_t)(m * 60); struct tm lt; localtime_r(&t, &lt);
        mod = lt.tm_hour * 60 + lt.tm_min; ymd = (lt.tm_year + 1900) * 10000 + (lt.tm_mon + 1) * 100 + lt.tm_mday;
    }
};
struct Lv { bool ice; int64_t det, P, D, V, tau; int side; };
struct SideState { int64_t P = -1, D = 0, V = 0, first = 0, last_sz = 0; bool ice = false, ctl_done = false; };

int64_t tk(double px) { return llround(px * 4.0); }   // 0.25-point ticks
}

int main(int argc, char** argv) {
    if (argc < 2) { std::fprintf(stderr, "usage: lp_ice_scan <mbo file>\n"); return 2; }
    setenv("TZ", "America/New_York", 1); tzset();
    hist::MboFeed feed({argv[1]}, INT64_MIN / 2, INT64_MAX / 2);
    std::vector<hist::Tick> ticks; std::deque<hist::Quote> quotes;
    EtClock et;
    std::vector<uint64_t> hist(2001, 0);
    // aggressor event accumulator
    int64_t ev_ts = -1, ev_size = 0; int ev_side = 0; double ev_px = 0;
    auto rth = [&](int64_t ts) { et.at(ts); return et.mod >= 9 * 60 + 35 && et.mod < 15 * 60 + 30; };
    auto flush_ev = [&]() {
        if (ev_ts < 0) return;
        if (rth(ev_ts)) {
            hist[std::min<int64_t>(ev_size, 2000)]++;
            if (ev_size >= 10) std::printf("L,%lld,%d,%lld,%.2f\n", (long long)ev_ts, ev_side, (long long)ev_size, ev_px);
        }
        ev_ts = -1; ev_size = 0;
    };
    // levels awaiting a break: bids keyed by P (broken by a trade ≤ P-1), asks by P (broken by ≥ P+1)
    std::multimap<int64_t, Lv> bid_lv, ask_lv;
    auto emit_lv = [&](const Lv& l, int64_t brk) {
        std::printf("I,%s,%lld,%d,%.2f,%lld,%lld,%lld,%lld\n", l.ice ? "ICE" : "CTL", (long long)l.det, l.side, l.P / 4.0,
                    (long long)l.D, (long long)l.V, (long long)l.tau, (long long)brk);
    };
    auto purge = [&](int64_t now) {
        for (auto* mp : { &bid_lv, &ask_lv })
            for (auto it = mp->begin(); it != mp->end();) {
                if (now - it->second.det > 61 * MIN_US) { emit_lv(it->second, -1); it = mp->erase(it); } else ++it;
            }
    };
    SideState bid, ask;
    int64_t last_purge_min = 0;
    auto on_quote = [&](const hist::Quote& q) {
        int64_t bp = tk(q.bid), ap = tk(q.ask);
        if (bp != bid.P) bid = SideState{}; bid.P = bp; bid.last_sz = q.bid_sz;
        if (ap != ask.P) ask = SideState{}; ask.P = ap; ask.last_sz = q.ask_sz;
    };
    auto ctl_check = [&](SideState& s, int side, int64_t now) {
        if (s.first && !s.ctl_done && now >= s.first + 1'000'000LL) {
            s.ctl_done = true;
            if (!s.ice && s.V < s.D && s.D > 0 && rth(s.first + 1'000'000LL)) {
                Lv l{false, s.first + 1'000'000LL, s.P, s.D, s.V, 1000, side};
                (side > 0 ? bid_lv : ask_lv).emplace(s.P, l);
            }
        }
    };
    auto on_tick = [&](const hist::Tick& t) {
        int side = t.is_buy ? +1 : -1;
        if (t.ts_us != ev_ts || side != ev_side) { flush_ev(); ev_ts = t.ts_us; ev_side = side; }
        ev_size += t.size; ev_px = t.price;
        int64_t p = tk(t.price);
        // breaks
        for (auto it = bid_lv.upper_bound(p); it != bid_lv.end();) {          // bid levels with P > p are traded through
            if (t.ts_us - it->second.det <= 61 * MIN_US) emit_lv(it->second, t.ts_us); else emit_lv(it->second, -1);
            it = bid_lv.erase(it);
        }
        for (auto it = ask_lv.begin(); it != ask_lv.end() && it->first < p;) {
            if (t.ts_us - it->second.det <= 61 * MIN_US) emit_lv(it->second, t.ts_us); else emit_lv(it->second, -1);
            it = ask_lv.erase(it);
        }
        // level episodes: a sell aggressor at the best bid hits the bid; a buy aggressor at the best ask lifts the ask
        SideState& s = t.is_buy ? ask : bid;
        if (s.P == p) {
            if (!s.first) { s.first = t.ts_us; s.D = s.last_sz; }
            s.V += t.size;
            if (!s.ice && s.D > 0 && s.V >= 3 * s.D && t.ts_us - s.first <= 60'000'000LL && rth(t.ts_us)) {
                s.ice = true;
                Lv l{true, t.ts_us, s.P, s.D, s.V, (t.ts_us - s.first) / 1000, t.is_buy ? -1 : +1};
                (t.is_buy ? ask_lv : bid_lv).emplace(s.P, l);
            }
        }
        ctl_check(bid, +1, t.ts_us); ctl_check(ask, -1, t.ts_us);
        int64_t m = t.ts_us / MIN_US;
        if (m != last_purge_min) { last_purge_min = m; purge(t.ts_us); }
    };
    while (feed.next_batch(ticks, quotes, 200000)) {
        size_t qi = 0;
        for (auto& t : ticks) {
            while (qi < quotes.size() && quotes[qi].ts_us <= t.ts_us) on_quote(quotes[qi++]);
            on_tick(t);
        }
        while (qi < quotes.size()) on_quote(quotes[qi++]);
        ticks.clear(); quotes.clear();
    }
    flush_ev();
    for (auto* mp : { &bid_lv, &ask_lv }) for (auto& kv : *mp) emit_lv(kv.second, -1);
    for (int i = 0; i <= 2000; ++i) if (hist[i]) std::printf("S,%d,%llu\n", i, (unsigned long long)hist[i]);
    std::fprintf(stderr, "%s: %s\n", argv[1], feed.summary().c_str());
    return 0;
}
