// flag1m_tick.cpp (2026-11-08) — research/preregistered/2026-11-08_flag_1m_tick.md. Read-only.
// Replays 1-minute flag trades (flag_1m_select.cpp FLAG1M_EXPORT) on the Databento MBO book, tick by tick: real fill of the entry
// stop (worst of trigger / print / best offer-bid before it), which of stop / target / flat prints first, real stop fills.
// Mode 0 = stop entry at the trigger; mode 1 = control: market entry on the first print from start, stop/target at the given DISTANCES.
// usage: flag1m_tick TRADES MONTH MBO_FILE...   TRADES lines: id,month,dir,start_utc_us,trigger,stop,target,flat_utc_us,mode
// out: id,filled,lag_s,entry_ideal,entry_real,kind_through,exit_ideal,exit_real,kind_touch,exit_touch_ideal,exit_touch_real
// Build: g++ -O2 -std=c++20 -Isrc -Isrc/history research/programs/flag1m_tick.cpp -o <bin> -lzstd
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

static constexpr double TK = 0.25;
struct T {
    long id = 0; int dir = 0, mode = 0; int64_t start = 0, flat = 0; double trig = 0, stop = 0, tgt = 0;
    int st = 0;   // 0 pending, 1 in trade, 2 done
    double lag = -1, ei = NAN, er = NAN; char kT = 'U', kH = 'U'; double xT = NAN, xTr = NAN, xH = NAN, xHr = NAN;
};
int main(int argc, char** argv) {
    if (argc < 4) { std::fprintf(stderr, "usage: flag1m_tick TRADES MONTH MBO_FILE...\n"); return 2; }
    const std::string month = argv[2]; std::vector<T> S;
    { std::ifstream f(argv[1]); std::string ln;
      while (std::getline(f, ln)) { std::stringstream ss(ln); std::string x[9]; for (auto& v : x) std::getline(ss, v, ',');
          if (x[1] != month) continue;
          T t; t.id = std::stol(x[0]); t.dir = std::stoi(x[2]); t.start = std::stoll(x[3]); t.trig = std::stod(x[4]); t.stop = std::stod(x[5]);
          t.tgt = std::stod(x[6]); t.flat = std::stoll(x[7]); t.mode = std::stoi(x[8]); S.push_back(t); } }
    if (S.empty()) return 0;
    std::sort(S.begin(), S.end(), [](const T& a, const T& b) { return a.start < b.start; });
    size_t nx = 0; std::vector<T*> act;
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
                if (inst == dom && b.synced) {
                    while (nx < S.size() && S[nx].start <= ts) act.push_back(&S[nx++]);
                    const double p = m->price / 1e9, bid = b.bb() ? b.bb() / 1e9 : NAN, ask = b.ba() ? b.ba() / 1e9 : NAN;
                    for (T* t : act) {
                        const int di = t->dir;
                        if (t->st == 0) {
                            if (ts > t->start + 60'000'000LL) { t->st = 2; continue; }
                            const double q = di > 0 ? ask : bid;
                            if (t->mode == 0) {
                                if (di * (p - t->trig) < -1e-9) continue;
                                t->ei = t->trig; double r = di > 0 ? std::max(t->trig, p) : std::min(t->trig, p);
                                if (std::isfinite(q)) r = di > 0 ? std::max(r, q) : std::min(r, q); t->er = r;
                            } else {
                                t->ei = p; t->er = std::isfinite(q) ? (di > 0 ? std::max(p, q) : std::min(p, q)) : p;
                                t->stop = p - di * t->stop; t->tgt = p + di * t->tgt;   // distances → prices
                            }
                            t->lag = (ts - t->start) / 1e6; t->st = 1; continue;   // the fill print does not also exit
                        }
                        if (t->st != 1) continue;
                        if (ts >= t->flat) { const double r = di > 0 ? (std::isfinite(bid) ? bid : p) : (std::isfinite(ask) ? ask : p);
                            if (t->kH == 'U') { t->kH = 'F'; t->xH = p; t->xHr = r; } if (t->kT == 'U') { t->kT = 'F'; t->xT = p; t->xTr = r; } t->st = 2; continue; }
                        if (di * (p - t->stop) <= 1e-9) { double r = di > 0 ? std::min(t->stop, p) : std::max(t->stop, p);
                            if (std::isfinite(di > 0 ? bid : ask)) r = di > 0 ? std::min(r, bid) : std::max(r, ask);
                            if (t->kH == 'U') { t->kH = 'S'; t->xH = t->stop; t->xHr = r; } if (t->kT == 'U') { t->kT = 'S'; t->xT = t->stop; t->xTr = r; } t->st = 2; continue; }
                        if (t->kT == 'U' && di * (p - t->tgt) >= -1e-9) { t->kT = 'T'; t->xT = t->tgt; t->xTr = t->tgt; }
                        if (di * (p - t->tgt) >= TK - 1e-9) { t->kH = 'T'; t->xH = t->tgt; t->xHr = t->tgt; t->st = 2; continue; }
                    }
                    act.erase(std::remove_if(act.begin(), act.end(), [](T* t) { return t->st == 2; }), act.end());
                }
            }
            b.apply(*m);
        }
    }
    for (T& t : S) std::printf("%ld,%d,%.3f,%.2f,%.2f,%c,%.2f,%.2f,%c,%.2f,%.2f\n", t.id, t.lag >= 0 ? 1 : 0, t.lag, t.ei, t.er, t.kH, t.xH, t.xHr, t.kT, t.xT, t.xTr);
    return 0;
}
