// flag_tick_grid.cpp (2026-11-08) — research/preregistered/2026-11-08_flag_tick_grid.md. Read-only.
// flag_tick.cpp's tick-bar flag, gridded: bar size × pole multiple × pullback band × session-trend filter × target (672 cells), each cell
// one position at a time, traded on the prints (stop entry 1 tick beyond the pole top, 12-bar life, cancelled below 50 % of the pole,
// stop 1 tick beyond the running flag low, flat 15:55 / 09:25). Windows NY 09:45-12:45, LONDON 03:00-06:00, ASIA 20:00-23:00 ET.
// usage: flag_tick_grid MBO_FILE...   out: cell,sess,dir,date,reg_min,fill_us,entry_ideal,entry_real,stop,target,kind,exit_real
// cell = (((n*4 + k)*2 + p)*3 + f)*4 + t   n: N {300,500,750,1000,1500,2000,3000} · k: pole {3,4,5,6}x · p: pullback {15-50, 15-35 %}
//        f: filter {strict, loose, none} · t: target {measured move, 1R, 1.5R, 2R}
// Engine: src/paper/tick_flag_engine.hpp (shared with the forward paper test). GRID_NS / GRID_SECS choose the bar sets.
// Build: g++ -O2 -std=c++20 -Isrc -Isrc/history research/programs/flag_tick_grid.cpp -o <bin> -lzstd
#include "dbn.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <map>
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

#include "paper/tick_flag_engine.hpp"
int main(int argc, char** argv) {
    if (argc < 2) { std::fprintf(stderr, "usage: flag_tick_grid MBO_FILE...\n"); return 2; }
    auto parse = [](const char* g, std::vector<int>& v) { v.clear(); std::string x(g); size_t a = 0; while (a < x.size()) { size_t b = x.find(',', a); if (b == std::string::npos) b = x.size(); if (b > a) v.push_back(std::stoi(x.substr(a, b - a))); a = b + 1; } };
    std::vector<int> NS = {300, 500, 750, 1000, 1500, 2000, 3000}, SECS;   // GRID_NS / GRID_SECS override (2026-11-08 extensions: 3000-8000 ticks; 1-5m time bars)
    if (const char* g = std::getenv("GRID_NS")) parse(g, NS);
    if (const char* g = std::getenv("GRID_SECS")) parse(g, SECS);
    tickflag::Engine E(NS, SECS);
    E.on_exit = [](const tickflag::Cell& c, char kind, double xr) {
        std::printf("%d,%d,%d,%d,%d,%lld,%.2f,%.2f,%.2f,%.2f,%c,%.2f\n", c.id, c.sess, c.dir, c.regDate, c.regMin, (long long)c.fillUs, c.ei, c.er, c.stop, c.tgt, kind, xr); };
    std::unordered_map<uint32_t, Book> books; std::unordered_map<uint32_t, uint64_t> cnt; uint32_t dom = 0; uint64_t dom_n = 0; int64_t day = -1;
    for (int fi = 1; fi < argc; ++fi) {
        dbn::Reader rd(argv[fi]); books.clear(); cnt.clear(); dom = 0; dom_n = 0; day = -1;
        while (const dbn::RecordHeader* hd = rd.next()) {
            const dbn::MboMsg* m = dbn::Reader::as_mbo(hd); if (!m) continue;
            const int64_t ts = (int64_t)(m->hd.ts_event / 1000); const uint32_t inst = m->hd.instrument_id;
            const int64_t d = ts / 86'400'000'000LL; if (d != day) { day = d; cnt.clear(); dom_n = 0; }
            Book& bk = books[inst];
            if (m->action == 'T' && m->size > 0 && m->price != dbn::kUndefPrice) {
                const uint64_t n = ++cnt[inst]; if (n > dom_n) { dom_n = n; dom = inst; }
                if (inst == dom && bk.synced) E.on_print(ts, m->price / 1e9, (double)m->size, bk.bb() ? bk.bb() / 1e9 : NAN, bk.ba() ? bk.ba() / 1e9 : NAN);
            }
            bk.apply(*m);
        }
    }
    return 0;
}
