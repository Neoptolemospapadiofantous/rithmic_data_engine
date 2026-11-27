// mbo_flag_flowexit.cpp (2026-11-08) — research/preregistered/2026-11-08_flag_flow_exit.md. Read-only.
// For each arm-D gap-side wick-flag trade in one MBO month: rebuild the front-contract NQ book from Databento MBO, find the FILL (first
// print at/through the trigger from the entry minute on, within 120 s) and measure over [fill, fill + 30 s] and [fill, fill + 60 s]:
// aggressor share in the trade's direction, the time-weighted top-of-book size imbalance (same side − far side) / sum, the last print
// price, and whether the stop or the target printed (the trade is over). Front contract = most prints since the start of the UTC day.
// usage: mbo_flag_flowexit TRADES_FILE MONTH(YYYY-MM) MBO_FILE...
//   TRADES_FILE lines: date,dir,entry_minute_utc_us,trigger,stop,target,month
// out: date,dir,entry_us,filled,fill_lag_s,done30,done60,agg30,agg60,imb30,imb60,px30,px60
// Build: g++ -O2 -std=c++20 -Isrc -Isrc/history research/programs/mbo_flag_flowexit.cpp -o <bin> -lzstd
#include "dbn.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

struct Book {   // mbo_flag_break.cpp's Book (the MboBook rules), sizes per level
    struct Order { int64_t price; uint32_t size; char side; };
    std::unordered_map<uint64_t, Order> orders;
    std::map<int64_t, uint64_t> bids, asks;
    bool synced = false;
    uint64_t& lv(char s, int64_t p) { return s == 'B' ? bids[p] : asks[p]; }
    void dec(char s, int64_t p, uint64_t q) { auto& m = s == 'B' ? bids : asks; auto it = m.find(p); if (it == m.end()) return;
        it->second -= std::min(it->second, q); if (it->second == 0) m.erase(it); }
    void add(uint64_t id, int64_t p, uint32_t sz, char s) {
        if ((s != 'B' && s != 'A') || sz == 0 || p == dbn::kUndefPrice) return;
        auto it = orders.find(id); if (it != orders.end()) { dec(it->second.side, it->second.price, it->second.size); orders.erase(it); }
        orders[id] = Order{p, sz, s}; lv(s, p) += sz;
    }
    void apply(const dbn::MboMsg& m) {
        switch (m.action) {
        case 'R': orders.clear(); bids.clear(); asks.clear(); synced = true; break;
        case 'A': add(m.order_id, m.price, m.size, m.side); break;
        case 'C': { auto it = orders.find(m.order_id); if (it == orders.end()) break; Order& o = it->second;
                    const uint32_t k = std::min(m.size, o.size); dec(o.side, o.price, k); o.size -= k; if (o.size == 0) orders.erase(it); break; }
        case 'M': { auto it = orders.find(m.order_id);
                    if (it == orders.end()) { add(m.order_id, m.price, m.size, m.side); break; }
                    Order& o = it->second;
                    if (o.price != m.price || o.side != m.side) { dec(o.side, o.price, o.size); orders.erase(it); if (m.size > 0) add(m.order_id, m.price, m.size, m.side); }
                    else { if (m.size < o.size) dec(o.side, o.price, o.size - m.size); else lv(o.side, o.price) += m.size - o.size;
                           o.size = m.size; if (o.size == 0) orders.erase(it); }
                    break; }
        default: break;
        }
    }
    int64_t bb() const { return bids.empty() ? 0 : bids.rbegin()->first; }
    int64_t ba() const { return asks.empty() ? 0 : asks.begin()->first; }
    double imb(int di) const {   // (same-side best size − far-side best size) / sum; NaN without both sides
        if (bids.empty() || asks.empty()) return NAN;
        const double bq = (double)bids.rbegin()->second, aq = (double)asks.begin()->second;
        const double nq = di > 0 ? bq : aq, fq = di > 0 ? aq : bq; return (nq + fq) > 0 ? (nq - fq) / (nq + fq) : NAN;
    }
};

static constexpr int64_t TICK = 250'000'000LL;   // 0.25 in DBN fixed-point (1e-9)
static constexpr int64_t W[2] = {30'000'000LL, 60'000'000LL};
struct St {
    int date = 0, dir = 0; int64_t min_us = 0, trig = 0, stop = 0, tgt = 0;
    bool filled = false, fin = false; int64_t fill = 0;
    double with[2] = {0, 0}, vol[2] = {0, 0}, px[2] = {NAN, NAN}; bool done[2] = {false, false};
    double imb_acc[2] = {0, 0}, imb_t[2] = {0, 0}, last_imb = NAN; int64_t last_t = 0;
};
static int64_t fx(const std::string& s) { return (int64_t)std::llround(std::stod(s) * 4) * TICK; }
// integrate the last imbalance value from last_t up to `to` (capped at each window's end)
static void integrate(St& st, int64_t to) {
    if (std::isnan(st.last_imb)) { st.last_t = to; return; }
    for (int w = 0; w < 2; ++w) {
        const int64_t end = st.fill + W[w], a = std::max(st.last_t, st.fill), b = std::min(to, end);
        if (b > a) { st.imb_acc[w] += st.last_imb * (double)(b - a); st.imb_t[w] += (double)(b - a); }
    }
    st.last_t = to;
}
int main(int argc, char** argv) {
    if (argc < 4) { std::fprintf(stderr, "usage: mbo_flag_flowexit TRADES MONTH MBO_FILE...\n"); return 2; }
    const std::string month = argv[2]; std::vector<St> S;
    { std::ifstream f(argv[1]); std::string ln;
      while (std::getline(f, ln)) { std::stringstream ss(ln); std::string x[7]; for (auto& v : x) std::getline(ss, v, ',');
          if (x[6] != month) continue;
          St s; s.date = std::stoi(x[0]); s.dir = std::stoi(x[1]); s.min_us = std::stoll(x[2]); s.trig = fx(x[3]); s.stop = fx(x[4]); s.tgt = fx(x[5]);
          S.push_back(s); } }
    if (S.empty()) return 0;
    std::unordered_map<uint32_t, Book> books; std::unordered_map<uint32_t, uint64_t> cnt; uint32_t dom = 0; uint64_t dom_n = 0; int64_t day = -1;
    for (int fi = 3; fi < argc; ++fi) {
        dbn::Reader rd(argv[fi]); books.clear(); cnt.clear(); dom = 0; dom_n = 0; day = -1;
        while (const dbn::RecordHeader* h = rd.next()) {
            const dbn::MboMsg* m = dbn::Reader::as_mbo(h); if (!m) continue;
            const int64_t ts = (int64_t)(m->hd.ts_event / 1000); const uint32_t inst = m->hd.instrument_id;
            const int64_t d = ts / 86'400'000'000LL; if (d != day) { day = d; cnt.clear(); dom_n = 0; }
            Book& b = books[inst];
            if (m->action == 'T' && m->size > 0 && m->price != dbn::kUndefPrice) {
                const uint64_t n = ++cnt[inst]; if (n > dom_n) { dom_n = n; dom = inst; }
                if (inst == dom) {
                    const bool buy = m->side == 'B' ? true : m->side == 'A' ? false : (b.ba() && m->price >= b.ba());
                    for (St& st : S) {
                        if (st.fin || ts < st.min_us) continue;
                        const int di = st.dir;
                        if (!st.filled) {
                            if (ts > st.min_us + 120'000'000LL) { st.fin = true; continue; }
                            if (!(b.synced && (di > 0 ? m->price >= st.trig : m->price <= st.trig))) continue;
                            st.filled = true; st.fill = ts; st.last_imb = b.imb(di); st.last_t = ts;   // the fill print counts in both windows
                        }
                        if (ts > st.fill + W[1]) { integrate(st, st.fill + W[1]); st.fin = true; continue; }
                        const bool with = di > 0 ? buy : !buy;
                        for (int w = 0; w < 2; ++w) if (ts <= st.fill + W[w]) {
                            st.vol[w] += m->size; if (with) st.with[w] += m->size; st.px[w] = m->price / 1e9;
                            if (di > 0 ? (m->price <= st.stop || m->price >= st.tgt) : (m->price >= st.stop || m->price <= st.tgt)) st.done[w] = true;
                        }
                    }
                }
            }
            b.apply(*m);
            if (inst == dom && m->action != 'T' && (m->flags & dbn::kFlagLast)) {   // top of book after a complete event
                for (St& st : S) {
                    if (!st.filled || st.fin) continue;
                    integrate(st, ts); st.last_imb = b.imb(st.dir);
                }
            }
        }
    }
    for (St& st : S) {
        if (st.filled && !st.fin) integrate(st, st.fill + W[1]);
        auto r = [](double a, double b) { return b > 0 ? a / b : NAN; };
        std::printf("%d,%d,%lld,%d,%.3f,%d,%d,%.4f,%.4f,%.4f,%.4f,%.2f,%.2f\n", st.date, st.dir, (long long)st.min_us, (int)st.filled,
                    st.filled ? (st.fill - st.min_us) / 1e6 : -1.0, (int)st.done[0], (int)st.done[1], r(st.with[0], st.vol[0]), r(st.with[1], st.vol[1]),
                    r(st.imb_acc[0], st.imb_t[0]), r(st.imb_acc[1], st.imb_t[1]), st.px[0], st.px[1]);
    }
    return 0;
}
