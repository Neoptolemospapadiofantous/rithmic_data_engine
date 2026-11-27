// flag_tick.cpp (2026-11-08) — research/preregistered/2026-11-08_flag_1m_tick.md Part 2. Read-only.
// Flags DETECTED on tick bars (N trade prints of the day's front contract, N = 500/1000/2000) with the 1m flag rule, traded on
// the prints: stop entry 1 tick beyond the pole top (12 bars, cancelled below 50 % of the pole), stop 1 tick beyond the running
// flag low, target = measured move, flat 15:55 / 09:25 ET. Registration windows NY 09:45-12:45, LONDON 03:00-06:00, ASIA 20:00-23:00.
// usage: flag_tick MBO_FILE...   out (stdout): one line per trade (header first)
// Build: g++ -O2 -std=c++20 -Isrc -Isrc/history research/programs/flag_tick.cpp -o <bin> -lzstd
#include "dbn.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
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

static int64_t days_from_civil(int y, unsigned m, unsigned d) { y -= m <= 2; const int era = (y >= 0 ? y : y - 399) / 400; const unsigned yoe = (unsigned)(y - era * 400);
    const unsigned doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1; const unsigned doe = yoe * 365 + yoe / 4 - yoe / 100 + doy; return era * 146097LL + (int64_t)doe - 719468; }
static void civil(int64_t z, int& y, int& m, int& d) { z += 719468; const int64_t era = (z >= 0 ? z : z - 146096) / 146097; const unsigned doe = (unsigned)(z - era * 146097);
    const unsigned yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365; const int yy = (int)yoe + (int)era * 400; const unsigned doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    const unsigned mp = (5 * doy + 2) / 153; d = (int)(doy - (153 * mp + 2) / 5 + 1); m = (int)(mp < 10 ? mp + 3 : mp - 9); y = yy + (m <= 2); }
static int64_t nth_sunday_utc(int y, int mo, int nth) { const int64_t d1 = days_from_civil(y, mo, 1); const int wd = (int)((d1 + 4) % 7); // 0 = Sunday
    return d1 + (7 - wd) % 7 + 7 * (nth - 1); }
static int64_t et_sec(int64_t utc) {   // US Eastern wall clock (DST 2nd Sun Mar 07:00 UTC → 1st Sun Nov 06:00 UTC)
    int y, m, d; civil(utc / 86400, y, m, d);
    const int64_t a = nth_sunday_utc(y, 3, 2) * 86400 + 7 * 3600, b = nth_sunday_utc(y, 11, 1) * 86400 + 6 * 3600;
    return utc + ((utc >= a && utc < b) ? -4 : -5) * 3600; }
struct Bar { double o, h, l, c; };
struct Eng {
    int N; int cnt = 0; Bar cur{}; std::vector<Bar> B; double sumR = 0;
    int lodBar[2] = {0, 0}; double lod[2] = {1e18, 1e18}; std::vector<int> regs[2];
    // 0 idle, 1 pending, 2 in trade
    int st = 0, dir = 0, nb = 0, pb = 0, regMin = 0, regDate = 0, sess = 0; double H = 0, M = 0, flo = 0, ar = 0, pull = 0; int64_t regUs = 0, fillUs = 0;
    double ei = 0, er = 0, stop = 0, tgt = 0; char kH = 'U', kT = 'U'; double xH = 0, xHr = 0, xT = 0, xTr = 0; int poleBars = 0;
};
int main(int argc, char** argv) {
    if (argc < 2) { std::fprintf(stderr, "usage: flag_tick MBO_FILE...\n"); return 2; }
    std::vector<Eng> E; for (int n : {500, 1000, 2000}) { Eng e; e.N = n; E.push_back(e); }
    std::unordered_map<uint32_t, Book> books; std::unordered_map<uint32_t, uint64_t> cnt; uint32_t dom = 0; uint64_t dom_n = 0; int64_t day = -1;
    int sessKey = -1, sessKind = -1; double so = 0, pv = 0, vv = 0, shi = -1e18, slo = 1e18;
    auto emit = [&](Eng& e) {
        std::printf("%d,%d,%d,%d,%d,%lld,%lld,%.2f,%.2f,%.2f,%.2f,%c,%.2f,%.2f,%c,%.2f,%.2f,%.2f,%.3f,%.3f,%d,%d\n", e.N, e.sess, e.dir, e.regDate, e.regMin,
            (long long)e.regUs, (long long)e.fillUs, e.ei, e.er, e.stop, e.tgt, e.kH, e.xH, e.xHr, e.kT, e.xT, e.xTr, e.M, e.ar, e.pull, e.pb, e.poleBars);
        e.st = 0; };
    std::printf("N,sess,dir,date,reg_min,reg_us,fill_us,entry_ideal,entry_real,stop,target,kind,exit_ideal,exit_real,kind_touch,exit_touch,exit_touch_real,pole,avg_bar,pull,pb,pole_bars\n");
    for (int fi = 1; fi < argc; ++fi) {
        dbn::Reader rd(argv[fi]); books.clear(); cnt.clear(); dom = 0; dom_n = 0; day = -1;
        while (const dbn::RecordHeader* hd = rd.next()) {
            const dbn::MboMsg* m = dbn::Reader::as_mbo(hd); if (!m) continue;
            const int64_t ts = (int64_t)(m->hd.ts_event / 1000); const uint32_t inst = m->hd.instrument_id;
            const int64_t d = ts / 86'400'000'000LL; if (d != day) { day = d; cnt.clear(); dom_n = 0; }
            Book& bk = books[inst];
            if (m->action == 'T' && m->size > 0 && m->price != dbn::kUndefPrice) {
                const uint64_t n = ++cnt[inst]; if (n > dom_n) { dom_n = n; dom = inst; }
                if (inst == dom && bk.synced) {
                    const double p = m->price / 1e9, bid = bk.bb() ? bk.bb() / 1e9 : NAN, ask = bk.ba() ? bk.ba() / 1e9 : NAN;
                    const int64_t et = et_sec(ts / 1'000'000); const int mod = (int)((et % 86400) / 60); int y, mo, dd; civil(et / 86400, y, mo, dd);
                    int kind = -1, key = -1;
                    if (mod >= 570 && mod < 960) { kind = 0; key = y * 10000 + mo * 100 + dd; }
                    else if (mod >= 1080 || mod < 570) { kind = 1; int64_t z = et / 86400 + (mod >= 1080 ? 1 : 0); int y2, m2, d2; civil(z, y2, m2, d2); key = y2 * 10000 + m2 * 100 + d2; }
                    // flat / session end for open trades and pending orders
                    const bool flatNow = (kind == 0 && mod >= 955) || (kind == 1 && mod >= 565 && mod < 570) || kind != sessKind || key != sessKey;
                    for (Eng& e : E) {
                        if (e.st == 1 && flatNow) e.st = 0;
                        if (e.st == 2) {
                            const int di = e.dir;
                            if (flatNow) { const double r = di > 0 ? (std::isfinite(bid) ? bid : p) : (std::isfinite(ask) ? ask : p);
                                if (e.kH == 'U') { e.kH = 'F'; e.xH = p; e.xHr = r; } if (e.kT == 'U') { e.kT = 'F'; e.xT = p; e.xTr = r; } emit(e); }
                            else if (di * (p - e.stop) <= 1e-9) { double r = di > 0 ? std::min(e.stop, p) : std::max(e.stop, p);
                                if (std::isfinite(di > 0 ? bid : ask)) r = di > 0 ? std::min(r, bid) : std::max(r, ask);
                                if (e.kH == 'U') { e.kH = 'S'; e.xH = e.stop; e.xHr = r; } if (e.kT == 'U') { e.kT = 'S'; e.xT = e.stop; e.xTr = r; } emit(e); }
                            else { if (e.kT == 'U' && di * (p - e.tgt) >= -1e-9) { e.kT = 'T'; e.xT = e.tgt; e.xTr = e.tgt; }
                                if (di * (p - e.tgt) >= 0.25 - 1e-9) { e.kH = 'T'; e.xH = e.tgt; e.xHr = e.tgt; emit(e); } }
                        }
                    }
                    if (kind != sessKind || key != sessKey) {   // new session
                        sessKind = kind; sessKey = key; so = p; pv = vv = 0; shi = -1e18; slo = 1e18;
                        for (Eng& e : E) { e.cnt = 0; e.B.clear(); e.sumR = 0; for (int s = 0; s < 2; ++s) { e.lod[s] = 1e18; e.lodBar[s] = 0; e.regs[s].clear(); } e.st = 0; }
                    }
                    if (kind < 0) { bk.apply(*m); continue; }
                    pv += p * m->size; vv += m->size; shi = std::max(shi, p); slo = std::min(slo, p);
                    const double vwap = vv > 0 ? pv / vv : p;
                    for (Eng& e : E) {
                        if (e.st == 1) {   // pending stop entry
                            const int di = e.dir; const double trig = di * (e.H + 0.25);
                            if (di * (p - trig) >= -1e-9) { const double stp = di * (e.flo - 0.25);
                                if (std::fabs(trig - stp) > 0.25) { double r = di > 0 ? std::max(trig, p) : std::min(trig, p); const double q = di > 0 ? ask : bid;
                                    if (std::isfinite(q)) r = di > 0 ? std::max(r, q) : std::min(r, q);
                                    e.st = 2; e.ei = trig; e.er = r; e.stop = stp; e.tgt = di * (e.H + e.M); e.fillUs = ts; e.kH = e.kT = 'U'; }
                                else e.st = 0; }
                            else e.flo = std::min(e.flo, di * p);
                        }
                        // build the bar
                        if (e.cnt == 0) e.cur = {p, p, p, p}; else { e.cur.h = std::max(e.cur.h, p); e.cur.l = std::min(e.cur.l, p); e.cur.c = p; }
                        if (++e.cnt < e.N) continue;
                        e.cnt = 0; e.B.push_back(e.cur); e.sumR += e.cur.h - e.cur.l; const int q = (int)e.B.size() - 1;
                        for (int s = 0; s < 2; ++s) { const double lw = s == 0 ? e.cur.l : -e.cur.h; if (lw < e.lod[s]) { e.lod[s] = lw; e.lodBar[s] = q; } }
                        if (e.st == 1) { e.nb++; const double c = e.dir * e.cur.c; if (c < e.H - 0.5 * e.M || e.nb >= 12) e.st = 0; }
                        if (e.st != 0 || q < 6) continue;
                        const int sess = kind == 0 ? 0 : (mod >= 1200 && mod < 1380 ? 1 : (mod >= 180 && mod < 360 ? 2 : -1));
                        if (sess < 0 || (sess == 0 && (mod < 585 || mod >= 765))) continue;
                        for (int di : {1, -1}) {
                            auto hi = [&](int k) { return di > 0 ? e.B[k].h : -e.B[k].l; }; auto lo = [&](int k) { return di > 0 ? e.B[k].l : -e.B[k].h; };
                            const int h = q - 2; const double H = hi(h); if (hi(h + 1) > H || hi(q) > H) continue;
                            int l = -1; double L = 1e18; for (int r = std::max(0, h - 15); r <= h - 2; ++r) if (lo(r) < L) { L = lo(r); l = r; } if (l < 0) continue;
                            bool okp = true; for (int r = l; r <= h; ++r) if (lo(r) < L) okp = false; if (!okp) continue;
                            const double ar = e.sumR / (q + 1), M = H - L; if (M < 4 * ar) continue;
                            const double fl0 = std::min(lo(h + 1), lo(q)), pull = (H - fl0) / M; if (pull < 0.15 || pull > 0.5) continue;
                            const double c = di * e.cur.c, so2 = di * so, vw = di * vwap, sh = di > 0 ? shi : -slo, sl = di > 0 ? slo : -shi;
                            if (!(c > so2 && c > vw && sh > sl && (c - so2) / (sh - sl) >= 0.55)) continue;
                            const int s = di > 0 ? 0 : 1; int pb = 1; for (int rb : e.regs[s]) if (rb > e.lodBar[s]) pb++; e.regs[s].push_back(q);
                            e.st = 1; e.dir = di; e.H = H; e.M = M; e.flo = fl0; e.nb = 0; e.pb = pb; e.ar = ar; e.pull = pull; e.sess = sess; e.regMin = mod; e.regDate = sessKey;
                            e.regUs = ts; e.poleBars = h - l; break;
                        }
                    }
                }
            }
            bk.apply(*m);
        }
    }
    return 0;
}
