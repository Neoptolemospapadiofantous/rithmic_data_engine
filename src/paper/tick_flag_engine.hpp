// tick_flag_engine.hpp (2026-11-08) — the tick-bar / time-bar flag engine shared by research/programs/flag_tick_grid.cpp (MBO
// history) and src/paper/tick_flag_paper.cpp (forward paper test on the collector's ticks), so both run identical rules.
// Rules: research/preregistered/2026-11-08_flag_tick_grid.md. Cells = bar set × pole multiple {3,4,5,6} × pullback band {15-50, 15-35 %}
// × session-trend filter {strict, loose, none} × target {measured move, 1R, 1.5R, 2R}; cell = (((n*4 + k)*2 + p)*3 + f)*4 + t.
// Feed every trade print of ONE contract in time order to on_print(); bid/ask NaN when unknown (fills then at trigger / print).
// Research/paper only — no orders.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <functional>
#include <vector>

namespace tickflag {
inline int64_t days_from_civil(int y, unsigned m, unsigned d) { y -= m <= 2; const int era = (y >= 0 ? y : y - 399) / 400; const unsigned yoe = (unsigned)(y - era * 400);
    const unsigned doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1; const unsigned doe = yoe * 365 + yoe / 4 - yoe / 100 + doy; return era * 146097LL + (int64_t)doe - 719468; }
inline void civil(int64_t z, int& y, int& m, int& d) { z += 719468; const int64_t era = (z >= 0 ? z : z - 146096) / 146097; const unsigned doe = (unsigned)(z - era * 146097);
    const unsigned yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365; const int yy = (int)yoe + (int)era * 400; const unsigned doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    const unsigned mp = (5 * doy + 2) / 153; d = (int)(doy - (153 * mp + 2) / 5 + 1); m = (int)(mp < 10 ? mp + 3 : mp - 9); y = yy + (m <= 2); }
inline int64_t nth_sunday_utc(int y, int mo, int nth) { const int64_t d1 = days_from_civil(y, mo, 1); const int wd = (int)((d1 + 4) % 7); // 0 = Sunday
    return d1 + (7 - wd) % 7 + 7 * (nth - 1); }
inline int64_t et_sec(int64_t utc) {   // US Eastern wall clock (DST 2nd Sun Mar 07:00 UTC → 1st Sun Nov 06:00 UTC)
    int y, m, d; civil(utc / 86400, y, m, d);
    const int64_t a = nth_sunday_utc(y, 3, 2) * 86400 + 7 * 3600, b = nth_sunday_utc(y, 11, 1) * 86400 + 6 * 3600;
    return utc + ((utc >= a && utc < b) ? -4 : -5) * 3600; }
struct Bar { double o, h, l, c; };
struct BarSet { int N; int secs = 0; int cnt = 0; int64_t bucket = -1; Bar cur{}; std::vector<Bar> B; double sumR = 0; };   // secs > 0 = TIME bar (the charts' 1-5m)
struct Cell {
    int id, bs; double k, pullHi; int filt, tgtMode;
    int st = 0, dir = 0, nb = 0, sess = 0, regMin = 0, regDate = 0; double H = 0, M = 0, flo = 0; int64_t fillUs = 0;
    double ei = 0, er = 0, stop = 0, tgt = 0;
};

class Engine {
public:
    std::vector<BarSet> BS; std::vector<Cell> C; std::vector<std::vector<int>> byBS;
    std::function<void(const Cell&, char kind, double exit_real)> on_exit;   // trade closed (S stop, T target, F flat)
    std::function<void(const Cell&)> on_fill;                                // entry filled (optional)
    Engine(const std::vector<int>& NS, const std::vector<int>& SECS) {
        for (int n : NS) { BarSet b; b.N = n; BS.push_back(b); } for (int sc : SECS) { BarSet b; b.N = 0; b.secs = sc; BS.push_back(b); }
        const int NB = (int)BS.size(); const double KS[4] = {3, 4, 5, 6}, PH[2] = {0.5, 0.35};
        for (int n = 0; n < NB; ++n) for (int k = 0; k < 4; ++k) for (int p = 0; p < 2; ++p) for (int f = 0; f < 3; ++f) for (int t = 0; t < 4; ++t) {
            Cell c{}; c.id = (((n * 4 + k) * 2 + p) * 3 + f) * 4 + t; c.bs = n; c.k = KS[k]; c.pullHi = PH[p]; c.filt = f; c.tgtMode = t; C.push_back(c); }
        byBS.assign(NB, {}); for (size_t i = 0; i < C.size(); ++i) byBS[C[i].bs].push_back((int)i);
    }
    void on_print(int64_t ts, double p, double size, double bid, double ask) {   // ts = UTC microseconds
        const int NB = (int)BS.size(); (void)NB;
                    const int64_t et = et_sec(ts / 1'000'000); const int mod = (int)((et % 86400) / 60); int y, mo, dd; civil(et / 86400, y, mo, dd);
                    int kind = -1, key = -1;
                    if (mod >= 570 && mod < 960) { kind = 0; key = y * 10000 + mo * 100 + dd; }
                    else if (mod >= 1080 || mod < 570) { kind = 1; int64_t z = et / 86400 + (mod >= 1080 ? 1 : 0); int y2, m2, d2; civil(z, y2, m2, d2); key = y2 * 10000 + m2 * 100 + d2; }
                    const bool flatNow = (kind == 0 && mod >= 955) || (kind == 1 && mod >= 565 && mod < 570) || kind != sessKind || key != sessKey;
                    for (Cell& c : C) {
                        if (c.st == 0) continue;
                        if (c.st == 1) {
                            if (flatNow) { c.st = 0; continue; }
                            const int di = c.dir; const double trig = di * (c.H + 0.25);
                            if (di * (p - trig) >= -1e-9) { const double stp = di * (c.flo - 0.25), risk = std::fabs(trig - stp);
                                if (risk > 0.25) { double r = di > 0 ? std::max(trig, p) : std::min(trig, p); const double q = di > 0 ? ask : bid;
                                    if (std::isfinite(q)) r = di > 0 ? std::max(r, q) : std::min(r, q);
                                    c.st = 2; c.ei = trig; c.er = r; c.stop = stp; c.fillUs = ts; if (on_fill) on_fill(c);
                                    const double km[4] = {0, 1.0, 1.5, 2.0};
                                    c.tgt = c.tgtMode == 0 ? di * (c.H + c.M) : trig + di * km[c.tgtMode] * risk; }
                                else c.st = 0; }
                            else c.flo = std::min(c.flo, di * p);
                            continue;
                        }
                        const int di = c.dir;   // in trade (the fill print does not also exit: st just became 2 above only via continue)
                        if (flatNow) { emit(c, 'F', di > 0 ? (std::isfinite(bid) ? bid : p) : (std::isfinite(ask) ? ask : p)); continue; }
                        if (di * (p - c.stop) <= 1e-9) { double r = di > 0 ? std::min(c.stop, p) : std::max(c.stop, p);
                            if (std::isfinite(di > 0 ? bid : ask)) { r = di > 0 ? std::min(r, bid) : std::max(r, ask); }
                            emit(c, 'S', r); continue; }
                        if (di * (p - c.tgt) >= 0.25 - 1e-9) emit(c, 'T', c.tgt);
                    }
                    if (kind != sessKind || key != sessKey) {
                        sessKind = kind; sessKey = key; so = p; pv = vv = 0; shi = -1e18; slo = 1e18;
                        for (BarSet& b : BS) { b.cnt = 0; b.bucket = -1; b.B.clear(); b.sumR = 0; }
                        for (Cell& c : C) c.st = 0;
                    }
                    if (kind < 0) return;
                    pv += p * size; vv += size; shi = std::max(shi, p); slo = std::min(slo, p);
                    const double vwap = vv > 0 ? pv / vv : p;
                    const int sess = kind == 0 ? 0 : (mod >= 1200 && mod < 1380 ? 1 : (mod >= 180 && mod < 360 ? 2 : -1));
                    const bool inWin = sess >= 0 && !(sess == 0 && (mod < 585 || mod >= 765));
                    for (int bi = 0; bi < NB; ++bi) {
                        BarSet& b = BS[bi];
                        if (b.secs > 0) {   // time bar: the bar closes when the first print of the next bucket arrives (as a chart does)
                            const int64_t bk2 = (et % 86400) / b.secs;
                            if (b.cnt == 0) { b.cur = {p, p, p, p}; b.cnt = 1; b.bucket = bk2; continue; }
                            if (bk2 == b.bucket) { b.cur.h = std::max(b.cur.h, p); b.cur.l = std::min(b.cur.l, p); b.cur.c = p; continue; }
                            b.B.push_back(b.cur); b.cur = {p, p, p, p}; b.bucket = bk2;
                        } else {
                            if (b.cnt == 0) b.cur = {p, p, p, p}; else { b.cur.h = std::max(b.cur.h, p); b.cur.l = std::min(b.cur.l, p); b.cur.c = p; }
                            if (++b.cnt < b.N) continue;
                            b.cnt = 0; b.B.push_back(b.cur);
                        }
                        const Bar& cl = b.B.back(); b.sumR += cl.h - cl.l; const int q = (int)b.B.size() - 1;
                        for (int ci : byBS[bi]) {
                            Cell& c = C[ci];
                            if (c.st == 1) { c.nb++; const double cc = c.dir * cl.c; if (cc < c.H - 0.5 * c.M || c.nb >= 12) c.st = 0; }
                            if (c.st != 0 || q < 6 || !inWin) continue;
                            for (int di : {1, -1}) {
                                auto hi = [&](int k) { return di > 0 ? b.B[k].h : -b.B[k].l; }; auto lo = [&](int k) { return di > 0 ? b.B[k].l : -b.B[k].h; };
                                const int h = q - 2; const double H = hi(h); if (hi(h + 1) > H || hi(q) > H) continue;
                                int l = -1; double L = 1e18; for (int r = std::max(0, h - 15); r <= h - 2; ++r) if (lo(r) < L) { L = lo(r); l = r; } if (l < 0) continue;
                                bool okp = true; for (int r = l; r <= h; ++r) if (lo(r) < L) okp = false; if (!okp) continue;
                                const double ar = b.sumR / (q + 1), M = H - L; if (M < c.k * ar) continue;
                                const double fl0 = std::min(lo(h + 1), lo(q)), pull = (H - fl0) / M; if (pull < 0.15 || pull > c.pullHi) continue;
                                const double cc = di * cl.c, so2 = di * so, vw = di * vwap, sh = di > 0 ? shi : -slo, sl = di > 0 ? slo : -shi;
                                if (c.filt <= 1 && !(cc > so2 && cc > vw)) continue;
                                if (c.filt == 0 && !(sh > sl && (cc - so2) / (sh - sl) >= 0.55)) continue;
                                c.st = 1; c.dir = di; c.H = H; c.M = M; c.flo = fl0; c.nb = 0; c.sess = sess; c.regMin = mod; c.regDate = sessKey; break;
                            }
                        }
                    }
    }
private:
    int sessKey = -1, sessKind = -1; double so = 0, pv = 0, vv = 0, shi = -1e18, slo = 1e18;
    void emit(Cell& c, char kind, double xr) { if (on_exit) on_exit(c, kind, xr); c.st = 0; }
};
}   // namespace tickflag
