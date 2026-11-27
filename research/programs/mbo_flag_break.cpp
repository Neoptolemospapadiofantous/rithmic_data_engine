// mbo_flag_break.cpp (2026-11-06) — research/preregistered/2026-11-06_mbo_flag_break.md. Read-only.
// For each gap-side wick-flag trade (arm D) in one MBO month: rebuild the full NQ.c.0 book from Databento MBO, find the BREAK (the first
// trade print at/through the trigger from the entry minute on) and record book / flow features known at or before it; the same at a
// CONTROL moment (the first print 2 ticks inside the flag from the trigger in the 5 minutes before the break).
// usage: mbo_flag_break TRADES_FILE MONTH(YYYY-MM) MBO_FILE...   TRADES_FILE lines: date,dir,entry_minute_utc_us,trigger,month
// Build: g++ -O2 -std=c++20 -Isrc -Isrc/history research/programs/mbo_flag_break.cpp -o <bin> -lzstd
#include "dbn.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <deque>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

struct Book {   // the MboBook rules (src/history/mbo_feed.hpp), with level access and fill-vs-cancel accounting
    struct Order { int64_t price; uint32_t size; char side; bool filled; };
    std::unordered_map<uint64_t, Order> orders;
    std::map<int64_t, uint64_t> bids, asks;
    bool synced = false;
    uint64_t& lv(char s, int64_t p) { return s == 'B' ? bids[p] : asks[p]; }
    void dec(char s, int64_t p, uint64_t q) { auto& m = s == 'B' ? bids : asks; auto it = m.find(p); if (it == m.end()) return;
        it->second -= std::min(it->second, q); if (it->second == 0) m.erase(it); }
    // hook: (side, price, qty, was_filled_order) on every size decrease
    template <class F> void apply(const dbn::MboMsg& m, F&& on_dec) {
        switch (m.action) {
        case 'R': orders.clear(); bids.clear(); asks.clear(); synced = true; break;
        case 'A': add(m.order_id, m.price, m.size, m.side); break;
        case 'C': { auto it = orders.find(m.order_id); if (it == orders.end()) break; Order& o = it->second;
                    const uint32_t k = std::min(m.size, o.size); dec(o.side, o.price, k); on_dec(o.side, o.price, k, o.filled);
                    o.size -= k; if (o.size == 0) orders.erase(it); break; }
        case 'M': { auto it = orders.find(m.order_id);
                    if (it == orders.end()) { add(m.order_id, m.price, m.size, m.side); break; }
                    Order& o = it->second;
                    if (o.price != m.price || o.side != m.side) { dec(o.side, o.price, o.size); on_dec(o.side, o.price, o.size, false);
                        const bool f = o.filled; orders.erase(it); if (m.size > 0) { add(m.order_id, m.price, m.size, m.side); orders[m.order_id].filled = f; } }
                    else { if (m.size < o.size) { dec(o.side, o.price, o.size - m.size); on_dec(o.side, o.price, o.size - m.size, o.filled); }
                           else lv(o.side, o.price) += m.size - o.size;
                           o.size = m.size; if (o.size == 0) orders.erase(it); }
                    break; }
        case 'F': { auto it = orders.find(m.order_id); if (it != orders.end()) it->second.filled = true; break; }
        default: break;
        }
    }
    void add(uint64_t id, int64_t p, uint32_t sz, char s) {
        if ((s != 'B' && s != 'A') || sz == 0 || p == dbn::kUndefPrice) return;
        auto it = orders.find(id); if (it != orders.end()) { dec(it->second.side, it->second.price, it->second.size); orders.erase(it); }
        orders[id] = Order{p, sz, s, false}; lv(s, p) += sz;
    }
    uint64_t at(char s, int64_t p) const { const auto& m = s == 'B' ? bids : asks; auto it = m.find(p); return it == m.end() ? 0 : it->second; }
    int64_t bb() const { return bids.empty() ? 0 : bids.rbegin()->first; }
    int64_t ba() const { return asks.empty() ? 0 : asks.begin()->first; }
    uint64_t within(char s, int64_t lo, int64_t hi) const { const auto& m = s == 'B' ? bids : asks; uint64_t q = 0;
        for (auto it = m.lower_bound(lo); it != m.end() && it->first <= hi; ++it) q += it->second; return q; }
};

static constexpr int64_t TICK = 250'000'000LL;   // 0.25 in DBN fixed-point (1e-9)
struct Tr { int date, dir; int64_t min_us; int64_t trig; };
struct Feat { bool ok = false; int64_t ts = 0; double size_trig = 0, size_best = 0, size_trig_30 = 0, cancel_share = NAN, agg10 = NAN, agg60 = NAN,
              imb5 = NAN, imb10 = NAN, iceberg = NAN, speed = NAN; };
struct State {
    Tr t; bool done = false; Feat brk, ctl;
    std::deque<std::pair<int64_t, double>> sec_size;      // (second, displayed size at the trigger level), last ~65 s
    double cum_exec = 0, cum_cancel = 0;                  // decreases at the trigger level: fills vs true cancels
    std::deque<std::tuple<int64_t, double, double>> sec_cum;   // (second, cum_exec, cum_cancel)
    double exec_at_trig = 0; std::deque<std::pair<int64_t, double>> trig_exec;   // trade prints AT the trigger price (time, size)
    int64_t last_sec = -1;
};
int main(int argc, char** argv) {
    if (argc < 4) { std::fprintf(stderr, "usage: mbo_flag_break TRADES MONTH MBO_FILE...\n"); return 2; }
    const std::string month = argv[2]; std::vector<State> S;
    { std::ifstream f(argv[1]); std::string ln;
      while (std::getline(f, ln)) { std::stringstream ss(ln); std::string x[5]; for (auto& v : x) std::getline(ss, v, ',');
          if (x[4] != month) continue; State s; s.t = Tr{std::stoi(x[0]), std::stoi(x[1]), std::stoll(x[2]), (int64_t)std::llround(std::stod(x[3]) * 4) * TICK}; S.push_back(s); } }
    if (S.empty()) return 0;
    std::unordered_map<uint32_t, Book> books; std::deque<std::tuple<int64_t, double, bool>> trades;   // (ts_us, size, buy)
    const int64_t first_start = S.front().t.min_us - 6 * 60'000'000LL;
    auto feats = [&](State& st, const Book& b, int64_t ts, Feat& F) {
        const int di = st.t.dir; const char far = di > 0 ? 'A' : 'B', near = di > 0 ? 'B' : 'A';
        F.ok = true; F.ts = ts; F.size_trig = (double)b.at(far, st.t.trig); F.size_best = (double)(di > 0 ? (b.asks.empty() ? 0 : b.asks.begin()->second) : (b.bids.empty() ? 0 : b.bids.rbegin()->second));
        const int64_t sec = ts / 1'000'000; double s30 = NAN, ce30 = NAN, cc30 = NAN, mx60 = 0;
        for (auto& [s, v] : st.sec_size) { if (s >= sec - 30 && std::isnan(s30)) s30 = v; if (s >= sec - 60) mx60 = std::max(mx60, v); }
        for (auto& [s, e, c] : st.sec_cum) if (s >= sec - 30) { ce30 = e; cc30 = c; break; }
        F.size_trig_30 = s30;
        if (!std::isnan(ce30)) { const double de = st.cum_exec - ce30, dc = st.cum_cancel - cc30; F.cancel_share = (de + dc) > 0 ? dc / (de + dc) : NAN; }
        double ex60 = 0; for (auto& [t, q] : st.trig_exec) if (t >= ts - 60'000'000LL) ex60 += q;
        mx60 = std::max(mx60, F.size_trig); F.iceberg = mx60 > 0 ? ex60 / mx60 : NAN;
        double a10 = 0, v10 = 0, a60 = 0, v60 = 0; int n10 = 0, nprior = 0;
        for (auto& [t, q, buy] : trades) { const bool with = di > 0 ? buy : !buy;
            if (t >= ts - 10'000'000LL) { v10 += q; if (with) a10 += q; ++n10; }
            if (t >= ts - 60'000'000LL) { v60 += q; if (with) a60 += q; }
            if (t >= ts - 70'000'000LL && t < ts - 10'000'000LL) ++nprior; }
        F.agg10 = v10 > 0 ? a10 / v10 : NAN; F.agg60 = v60 > 0 ? a60 / v60 : NAN; F.speed = nprior > 0 ? n10 / (nprior / 6.0) : NAN;
        if (b.bb() && b.ba()) { const int64_t mid2 = b.bb() + b.ba();   // 2 × mid
            for (int N : {5, 10}) { const int64_t lo = (mid2 - 2 * N * TICK) / 2, hi = (mid2 + 2 * N * TICK) / 2;
                const double nq = (double)b.within(near, lo, hi), fq = (double)b.within(far, lo, hi);
                (N == 5 ? F.imb5 : F.imb10) = (nq + fq) > 0 ? (nq - fq) / (nq + fq) : NAN; } }
    };
    for (int fi = 3; fi < argc; ++fi) {
        dbn::Reader rd(argv[fi]); books.clear();
        while (const dbn::RecordHeader* h = rd.next()) {
            const dbn::MboMsg* m = dbn::Reader::as_mbo(h); if (!m) continue;
            const int64_t ts = (int64_t)(m->hd.ts_event / 1000); Book& b = books[m->hd.instrument_id];
            if (m->action == 'T' && m->size > 0 && m->price != dbn::kUndefPrice && ts >= first_start) {
                const bool buy = m->side == 'B' ? true : m->side == 'A' ? false : (b.ba() && m->price >= b.ba());
                trades.emplace_back(ts, (double)m->size, buy); while (!trades.empty() && std::get<0>(trades.front()) < ts - 75'000'000LL) trades.pop_front();
                for (State& st : S) {
                    if (st.done || ts < st.t.min_us - 5 * 60'000'000LL) continue;
                    if (ts > st.t.min_us + 120'000'000LL) { st.done = true; continue; }
                    const int di = st.t.dir;
                    if (m->price == st.t.trig) { st.trig_exec.emplace_back(ts, (double)m->size); }
                    if (b.synced && !st.ctl.ok && ts < st.t.min_us + 60'000'000LL && m->price == st.t.trig - di * 2 * TICK) feats(st, b, ts, st.ctl);
                    if (b.synced && ts >= st.t.min_us && (di > 0 ? m->price >= st.t.trig : m->price <= st.t.trig)) { feats(st, b, ts, st.brk); st.done = true; }
                }
            }
            b.apply(*m, [&](char side, int64_t p, uint32_t q, bool filled) {
                for (State& st : S) if (!st.done && ts >= st.t.min_us - 6 * 60'000'000LL && p == st.t.trig && side == (st.t.dir > 0 ? 'A' : 'B')) {
                    if (filled) st.cum_exec += q; else st.cum_cancel += q; } });
            if (m->flags & dbn::kFlagLast) {   // once per second per watched trade: the trigger level's displayed size and the cumulative counters
                const int64_t sec = ts / 1'000'000;
                for (State& st : S) {
                    if (st.done || ts < st.t.min_us - 6 * 60'000'000LL || sec == st.last_sec) continue;
                    st.last_sec = sec; st.sec_size.emplace_back(sec, (double)b.at(st.t.dir > 0 ? 'A' : 'B', st.t.trig));
                    st.sec_cum.emplace_back(sec, st.cum_exec, st.cum_cancel);
                    while (!st.sec_size.empty() && st.sec_size.front().first < sec - 65) st.sec_size.pop_front();
                    while (!st.sec_cum.empty() && std::get<0>(st.sec_cum.front()) < sec - 65) st.sec_cum.pop_front();
                    while (!st.trig_exec.empty() && st.trig_exec.front().first < ts - 65'000'000LL) st.trig_exec.pop_front();
                }
            }
        }
    }
    auto pr = [](const Feat& F) { char b[256]; if (!F.ok) return std::string(",,,,,,,,,,");
        std::snprintf(b, sizeof b, ",%.0f,%.0f,%.0f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f", F.size_trig, F.size_best, F.size_trig_30, F.cancel_share,
                      F.agg10, F.agg60, F.imb5, F.imb10, F.iceberg, F.speed); return std::string(b); };
    for (const State& st : S) std::printf("%d,%d,%lld,%d,%lld%s%s\n", st.t.date, st.t.dir, (long long)st.t.min_us, (int)st.brk.ok,
                                          (long long)(st.brk.ok ? st.brk.ts - st.t.min_us : -1), pr(st.brk).c_str(), pr(st.ctl).c_str());
    return 0;
}
