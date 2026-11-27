// flagimp_entry.cpp (2026-11-08) — research/preregistered/2026-11-08_flagimp_entry.md. Read-only.
// Sub-minute entry refinements on the SAME 1-minute gap-side wick-flag trades (arm D, wf_tfs "1"), replayed on the Databento MBO
// book tick by tick. Copy-and-extend of flag1m_tick.cpp (that file is unchanged). Legs per trade:
//   B     stop entry at the trigger at the BREAK (first print at/through the trigger inside the entry minute)
//   H5 H15 H30   break holds N s: market entry at the first print >= break + N s if it is still at/through the trigger, below the
//                target, and the stop has not printed since the break; else no trade
//   RT60  limit at the trigger after the break, 60 s, filled by a print 1 tick THROUGH it; cancelled if the target prints first
//   RT60T same, filled by a print AT the trigger (touch; sensitivity only)
//   RT_LAT_MS=<ms> in the environment (post-hoc sensitivity): the retest limit is live only from break + ms (order latency)
//   TS15 TS30    entry as B, stop = 1 tick past the extreme against the trade of the prints in the last W s before the break
//                (only when tighter than the wick stop)
// Fills as flag1m_tick: market/stop entry real = worst of reference, print, best offer/bid before it; stop exit real = worst of stop,
// print, best bid/offer; target = a print 1 tick through (filled at the target); flat = first print >= flat time at bid/offer.
// usage: flagimp_entry TRADES MONTH MBO_FILE...   TRADES lines: id,month,dir,start_utc_us,trigger,stop,target,flat_utc_us
// out: id,leg,filled,lag_s,entry_ideal,entry_real,stop,kind(S/T/F/U),exit_ideal,exit_real
// Build: g++ -O2 -std=c++20 -Isrc -Isrc/history research/programs/flagimp_entry.cpp -o <bin> -lzstd
#include "dbn.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <deque>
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
enum LegKind { L_B, L_H, L_RT, L_RTT, L_TS };
struct Leg {
    const char* name; LegKind kind; int par;     // par = N s (H), W s (TS), K s (RT)
    int st = 0;                                  // 0 pending, 1 in trade, 2 done
    double lag = -1, ei = NAN, er = NAN, stop = NAN; char k = 'U'; double xi = NAN, xr = NAN;
};
struct T {
    long id = 0; int dir = 0; int64_t start = 0, flat = 0; double trig = 0, stop = 0, tgt = 0;
    int64_t tb = -1;                 // break time (us)
    bool stop_seen = false, tgt_seen = false;   // since the break (prints after the break print)
    bool done = false; std::vector<Leg> L;
};
static std::vector<Leg> make_legs() {
    return { {"B", L_B, 0}, {"H5", L_H, 5}, {"H15", L_H, 15}, {"H30", L_H, 30}, {"RT60", L_RT, 60}, {"RT60T", L_RTT, 60},
             {"TS15", L_TS, 15}, {"TS30", L_TS, 30} };
}
int main(int argc, char** argv) {
    if (argc < 4) { std::fprintf(stderr, "usage: flagimp_entry TRADES MONTH MBO_FILE...\n"); return 2; }
    const std::string month = argv[2]; std::vector<T> S;
    { std::ifstream f(argv[1]); std::string ln;
      while (std::getline(f, ln)) { std::stringstream ss(ln); std::string x[8]; for (auto& v : x) std::getline(ss, v, ',');
          if (x[1] != month) continue;
          T t; t.id = std::stol(x[0]); t.dir = std::stoi(x[2]); t.start = std::stoll(x[3]); t.trig = std::stod(x[4]); t.stop = std::stod(x[5]);
          t.tgt = std::stod(x[6]); t.flat = std::stoll(x[7]); t.L = make_legs(); S.push_back(t); } }
    if (S.empty()) return 0;
    std::sort(S.begin(), S.end(), [](const T& a, const T& b) { return a.start < b.start; });
    size_t nx = 0; std::vector<T*> act;
    const double RT_LAT = std::getenv("RT_LAT_MS") ? std::atof(std::getenv("RT_LAT_MS")) / 1000.0 : 0.0;
    std::deque<std::pair<int64_t, double>> hist;   // front-contract prints, last 60 s
    std::unordered_map<uint32_t, Book> books; std::unordered_map<uint32_t, uint64_t> cnt; uint32_t dom = 0; uint64_t dom_n = 0; int64_t day = -1;
    for (int fi = 3; fi < argc; ++fi) {
        dbn::Reader rd(argv[fi]); books.clear(); cnt.clear(); dom = 0; dom_n = 0; day = -1; hist.clear();
        while (const dbn::RecordHeader* h = rd.next()) {
            const dbn::MboMsg* m = dbn::Reader::as_mbo(h); if (!m) continue;
            const int64_t ts = (int64_t)(m->hd.ts_event / 1000); const uint32_t inst = m->hd.instrument_id;
            const int64_t d = ts / 86'400'000'000LL; if (d != day) { day = d; cnt.clear(); dom_n = 0; }
            Book& b = books[inst];
            if (m->action == 'T' && m->size > 0 && m->price != dbn::kUndefPrice) {
                const uint64_t n = ++cnt[inst]; if (n > dom_n) { if (inst != dom) hist.clear(); dom_n = n; dom = inst; }
                if (inst == dom && b.synced) {
                    while (nx < S.size() && S[nx].start <= ts) act.push_back(&S[nx++]);
                    const double p = m->price / 1e9, bid = b.bb() ? b.bb() / 1e9 : NAN, ask = b.ba() ? b.ba() / 1e9 : NAN;
                    while (!hist.empty() && hist.front().first < ts - 60'000'000LL) hist.pop_front();
                    for (T* t : act) {
                        const int di = t->dir; const double qin = di > 0 ? ask : bid, qout = di > 0 ? bid : ask;
                        auto worse_in = [&](double r) { if (std::isfinite(qin)) r = di > 0 ? std::max(r, qin) : std::min(r, qin); return r; };
                        if (t->tb < 0) {   // waiting for the break
                            if (ts > t->start + 60'000'000LL) { t->done = true; continue; }
                            if (di * (p - t->trig) < -1e-9) continue;
                            t->tb = ts;
                            for (Leg& g : t->L) {
                                if (g.kind == L_B || g.kind == L_TS) {
                                    g.ei = t->trig; g.er = worse_in(di > 0 ? std::max(t->trig, p) : std::min(t->trig, p)); g.lag = 0; g.st = 1;
                                    g.stop = t->stop;
                                    if (g.kind == L_TS) {   // extreme against the trade of prints in [tb - W, tb)
                                        double ex = NAN;
                                        for (auto& [hts, hp] : hist) if (hts >= ts - (int64_t)g.par * 1'000'000LL)
                                            ex = std::isfinite(ex) ? (di > 0 ? std::min(ex, hp) : std::max(ex, hp)) : hp;
                                        if (std::isfinite(ex)) { const double s2 = ex - di * TK; if (di * (s2 - t->stop) > 1e-9 && di * (t->trig - s2) > 1e-9) g.stop = s2; }
                                    }
                                } else g.stop = t->stop;
                            }
                            continue;   // the break print does not also exit / fill a retest
                        }
                        const double sec = (ts - t->tb) / 1e6;
                        bool alive = false;
                        for (Leg& g : t->L) {
                            if (g.st == 2) continue;
                            if (g.st == 0) {
                                if (g.kind == L_H) {
                                    if (sec < g.par) { alive = true; continue; }
                                    if (!t->stop_seen && !t->tgt_seen && di * (p - t->trig) >= -1e-9 && di * (p - t->tgt) < TK - 1e-9 && ts < t->flat) {
                                        g.ei = p; g.er = worse_in(p); g.lag = sec; g.st = 1; alive = true;
                                    } else g.st = 2;
                                    continue;
                                }
                                if (g.kind == L_RT || g.kind == L_RTT) {
                                    if (sec > g.par || t->tgt_seen || ts >= t->flat) { g.st = 2; continue; }
                                    if (sec < RT_LAT) { alive = true; continue; }
                                    const double need = g.kind == L_RT ? -TK : 0.0;
                                    if (di * (p - t->trig) <= need + 1e-9) { g.ei = t->trig; g.er = t->trig; g.lag = sec; g.st = 1; }
                                    alive = true; continue;
                                }
                                g.st = 2; continue;
                            }
                            // in trade
                            if (ts >= t->flat) { g.k = 'F'; g.xi = p; g.xr = std::isfinite(qout) ? qout : p; g.st = 2; continue; }
                            if (di * (p - g.stop) <= 1e-9) { double r = di > 0 ? std::min(g.stop, p) : std::max(g.stop, p);
                                if (std::isfinite(qout)) r = di > 0 ? std::min(r, qout) : std::max(r, qout);
                                g.k = 'S'; g.xi = g.stop; g.xr = r; g.st = 2; continue; }
                            if (di * (p - t->tgt) >= TK - 1e-9) { g.k = 'T'; g.xi = t->tgt; g.xr = t->tgt; g.st = 2; continue; }
                            alive = true;
                        }
                        // flags for later prints (this print included, after the legs saw the earlier state)
                        if (di * (p - t->stop) <= 1e-9) t->stop_seen = true;
                        if (di * (p - t->tgt) >= TK - 1e-9) t->tgt_seen = true;
                        if (!alive) t->done = true;
                    }
                    act.erase(std::remove_if(act.begin(), act.end(), [](T* t) { return t->done; }), act.end());
                    hist.emplace_back(ts, p);
                }
            }
            b.apply(*m);
        }
    }
    for (T& t : S) for (Leg& g : t.L)
        std::printf("%ld,%s,%d,%.3f,%.2f,%.2f,%.2f,%c,%.2f,%.2f\n", t.id, g.name, g.lag >= 0 ? 1 : 0, g.lag, g.ei, g.er, g.stop, g.k, g.xi, g.xr);
    return 0;
}
