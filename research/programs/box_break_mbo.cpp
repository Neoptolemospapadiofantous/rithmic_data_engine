// box_break_mbo.cpp (2026-11-22) — research/preregistered/2026-11-22_box_break_mbo.md. Read-only.
// For each 20+ minute box break in one MBO month: rebuild the NQ book from Databento MBO and measure, no later than the break
// bar's close: large-lot share of the aggressor volume with the break (M1), far-side size cancelled vs filled at the edge and
// the 3 ticks beyond (M2), new far-side orders there (M3), contracts traded within 1 tick of the edge in the 10 minutes before (M4).
// usage: box_break_mbo EVENTS MONTH(YYYY-MM) MBO_FILE...   EVENTS lines: date,dir,bar_start_utc_us,edge,month   (sorted by time)
// out:   date,dir,bar_start_us,big_vol,dir_vol,cancelled,filled,added,abs_vol
// Build: g++ -O2 -std=c++20 -Isrc -Isrc/history research/programs/box_break_mbo.cpp -o <bin> -lzstd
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

struct Book {   // order tracking of mbo_flag_break.cpp (the MboBook rules) — only what fill-vs-cancel accounting needs
    struct Order { int64_t price; uint32_t size; char side; bool filled; };
    std::unordered_map<uint64_t, Order> orders;
    template <class F, class G> void apply(const dbn::MboMsg& m, F&& on_dec, G&& on_add) {
        switch (m.action) {
        case 'R': orders.clear(); break;
        case 'A': add(m.order_id, m.price, m.size, m.side, on_add); break;
        case 'C': { auto it = orders.find(m.order_id); if (it == orders.end()) break; Order& o = it->second;
                    const uint32_t k = std::min(m.size, o.size); on_dec(o.side, o.price, k, o.filled);
                    o.size -= k; if (o.size == 0) orders.erase(it); break; }
        case 'M': { auto it = orders.find(m.order_id);
                    if (it == orders.end()) { add(m.order_id, m.price, m.size, m.side, on_add); break; }
                    Order& o = it->second;
                    if (o.price != m.price || o.side != m.side) { on_dec(o.side, o.price, o.size, false);
                        const bool f = o.filled; orders.erase(it); if (m.size > 0) { add(m.order_id, m.price, m.size, m.side, on_add); auto j = orders.find(m.order_id); if (j != orders.end()) j->second.filled = f; } }
                    else { if (m.size < o.size) on_dec(o.side, o.price, o.size - m.size, o.filled);
                           else if (m.size > o.size) on_add(o.side, o.price, m.size - o.size);
                           o.size = m.size; if (o.size == 0) orders.erase(it); }
                    break; }
        case 'F': { auto it = orders.find(m.order_id); if (it != orders.end()) it->second.filled = true; break; }
        default: break;
        }
    }
    template <class G> void add(uint64_t id, int64_t p, uint32_t sz, char s, G&& on_add) {
        if ((s != 'B' && s != 'A') || sz == 0 || p == dbn::kUndefPrice) return;
        orders[id] = Order{p, sz, s, false}; on_add(s, p, sz);
    }
};
static constexpr int64_t TICK = 250'000'000LL, MIN = 60'000'000LL;
struct Ev { int date, dir; int64_t t0, edge; double big = 0, dirv = 0, canc = 0, fill = 0, added = 0, absv = 0; int64_t ev_ts = -1; char ev_side = 0; double ev_sz = 0; };
int main(int argc, char** argv) {
    if (argc < 4) { std::fprintf(stderr, "usage: box_break_mbo EVENTS MONTH MBO_FILE...\n"); return 2; }
    const std::string month = argv[2]; std::vector<Ev> S;
    { std::ifstream f(argv[1]); std::string ln;
      while (std::getline(f, ln)) { std::stringstream ss(ln); std::string x[5]; for (auto& v : x) std::getline(ss, v, ',');
          if (x[4] != month) continue; Ev e; e.date = std::stoi(x[0]); e.dir = std::stoi(x[1]); e.t0 = std::stoll(x[2]); e.edge = (int64_t)std::llround(std::stod(x[3]) * 4) * TICK; S.push_back(e); } }
    if (S.empty()) return 0;
    std::sort(S.begin(), S.end(), [](const Ev& a, const Ev& b) { return a.t0 < b.t0; });
    auto flush = [](Ev& e) { if (e.ev_ts >= 0) { e.dirv += e.ev_sz; if (e.ev_sz >= 10) e.big += e.ev_sz; e.ev_ts = -1; e.ev_sz = 0; } };
    std::unordered_map<uint32_t, Book> books; size_t lo = 0;                    // S[lo..] = events whose window has not ended
    for (int fi = 3; fi < argc; ++fi) {
        dbn::Reader rd(argv[fi]); books.clear();
        while (const dbn::RecordHeader* h = rd.next()) {
            const dbn::MboMsg* m = dbn::Reader::as_mbo(h); if (!m) continue;
            const int64_t ts = (int64_t)(m->hd.ts_event / 1000);
            while (lo < S.size() && ts >= S[lo].t0 + MIN) { flush(S[lo]); ++lo; }
            if (lo >= S.size()) break;
            Book& b = books[m->hd.instrument_id];
            const bool live = ts >= S[lo].t0 - 10 * MIN;                         // inside some event's window (events sorted; windows may overlap)
            if (live && m->action == 'T' && m->size > 0 && m->price != dbn::kUndefPrice) {
                for (size_t i = lo; i < S.size() && ts >= S[i].t0 - 10 * MIN; ++i) { Ev& e = S[i];
                    if (ts < e.t0) { if (std::llabs(m->price - e.edge) <= TICK) e.absv += m->size; }
                    else if (m->side == (e.dir > 0 ? 'B' : 'A')) {
                        if (ts == e.ev_ts) e.ev_sz += m->size; else { flush(e); e.ev_ts = ts; e.ev_sz = m->size; } } }
            }
            b.apply(*m,
                [&](char side, int64_t p, uint32_t q, bool filled) { if (!live) return;
                    for (size_t i = lo; i < S.size() && ts >= S[i].t0 - 10 * MIN; ++i) { Ev& e = S[i];
                        if (ts >= e.t0 - MIN && side == (e.dir > 0 ? 'A' : 'B')) { const int64_t d = (p - e.edge) * e.dir;
                            if (d >= 0 && d <= 3 * TICK) (filled ? e.fill : e.canc) += q; } } },
                [&](char side, int64_t p, uint32_t q) { if (!live) return;
                    for (size_t i = lo; i < S.size() && ts >= S[i].t0 - 10 * MIN; ++i) { Ev& e = S[i];
                        if (ts >= e.t0 - MIN && side == (e.dir > 0 ? 'A' : 'B')) { const int64_t d = (p - e.edge) * e.dir;
                            if (d >= 0 && d <= 3 * TICK) e.added += q; } } });
        }
    }
    for (Ev& e : S) { flush(e); std::printf("%d,%d,%lld,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f\n", e.date, e.dir, (long long)e.t0, e.big, e.dirv, e.canc, e.fill, e.added, e.absv); }
    return 0;
}
