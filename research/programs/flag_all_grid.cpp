// flag_all_grid.cpp (2026-11-09, founder: "from /flags/research all flags on all sessions and times, do a grid for sessions, trades a
// day, pnl, drawdown, points a session … for all years … a full grid with parameters to see if just taking 1-3 trades automated would
// give us the edge we want"). Read-only research over data/edge_lab/cache/NQ.csv (1m, ET wall-clock epochs).
//
// DETECTION = a C++ port of the page's recall tier, detectAll() in bot/frontend/src/lib/flags.ts (2026-10-21): pole = lowest low of
// the 30 bars before a top up to that top (top = highest high since the pole start), ≥ 1.5× the session's average chart bar and
// ≥ 0.05 × ATR14; flag = 1..12 bars after the top whose highs stay within 10 % of the pole above it, pullback 2-70 %, flag range < 80 %
// of the pole, no close under 60 % down the pole; registers at the first chart bar that qualifies; one flag per pole; followed on the
// 1-minute bars: a print above the pause high = entry (top + 1 tick, or the bar open if it gaps through), stop = the flag low − 1 tick
// (the low keeps updating until the break); a chart-bar close under 50 % of the pole = failed, 12 chart bars = expired. Bears mirrored.
// Differences from the page, stated: the page skips tops already shown by the researched/inner tiers (here every flag is in the set —
// the union is the same set of shapes); EMA 9/20 for the rank are seeded at the session's first chart bar (the page warms up on earlier
// bars); ATR14 = mean RTH high-low of the 14 completed sessions before the window.
// RANK = the page's frozen 6 checks: pole ≥ 0.4 ATR · session context strict (close beyond session open + VWAP, path ≥ 0.55) · pole
// crossed the session open / prior RTH high / low · first impulse since the low of day · < 2 EMA 9/20 flips in 20 chart bars ·
// pullback ≥ 15 %.
//
// SESSIONS (context starts at the session open: its own open, VWAP, high/low, average bar; prior RTH = the last completed 09:30-16:00):
//   ASIA 18:00→03:00 · CHINA 21:30→03:00 · LONDON 03:00→09:25 · PRE 07:00→09:25 · DATA 08:30→09:25 · NY 09:30→15:55
// WINDOWS (entry window inside a session; flat at the session end): see W[] below.
// GRID per window: chart 1|2|3|4|5|any × side both|ctx (beyond session open + VWAP at registration)|gap (with session open − last NY
// close) × rank ≥ 0|3|4|5 × trades/day 1|2|3 × exit mm (measured move: target top + pole) | r1 | r2 | r3 (k × R) | tr05 (stop trails
// best − 0.5 R from the entry, no target) | mmbe (measured move, stop to entry after a 1m close ≥ +1 R) × stop-after-first-win off|on.
// One position at a time; the next flag is taken only after the previous trade is flat. Cost 0.25 pt per round trip ($5 on NQ).
// Fill path per 1m bar: open, low, high, close for an up bar; open, high, low, close for a down bar (the replay convention).
//
// OUT: research/programs/out/flag_all_grid/cells.csv (every cell, per-year points), report.txt (top cells, era splits, walk-forward).
// Build: g++ -O2 -std=c++20 research/programs/flag_all_grid.cpp -o <bin>   (no project headers)
#include <algorithm>
#include <cmath>
#include <ctime>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <set>
#include <string>
#include <vector>

struct Bar { long t; double o, h, l, c, v; };
static int ymd(long ep) { time_t t = ep; struct tm g; gmtime_r(&t, &g); return (g.tm_year + 1900) * 10000 + (g.tm_mon + 1) * 100 + g.tm_mday; }
static int mod(long ep) { return (int)((ep % 86400) / 60); }
static const double TICK = 0.25, COST = 0.25;

struct Sess { const char* name; int start, len; };            // start = minute of day, len minutes
static const Sess S[] = {{"ASIA", 18 * 60, 540}, {"CHINA", 21 * 60 + 30, 330}, {"LONDON", 180, 385}, {"PRE", 420, 145}, {"DATA", 510, 55}, {"NY", 570, 385}};
static const int NS = 6;
struct Win { const char* name; int sess, from, to; };          // entry window [from, to) as minute of day
static const Win W[] = {
    {"ASIA_open 18:10-19:30", 0, 18 * 60 + 10, 19 * 60 + 30}, {"ASIA_all 18:10-02:50", 0, 18 * 60 + 10, 170},
    {"CHINA 21:40-02:50", 1, 21 * 60 + 40, 170}, {"LONDON_open 03:10-05:00", 2, 190, 300}, {"LONDON_all 03:10-09:15", 2, 190, 555},
    {"PRE 07:10-09:15", 3, 430, 555}, {"DATA 08:40-09:20", 4, 520, 560}, {"NY_open 09:40-10:30", 5, 580, 630},
    {"NY_am 09:40-11:30", 5, 580, 690}, {"NY_mid 11:30-15:00", 5, 690, 900}, {"NY_last 15:00-15:45", 5, 900, 945},
    {"NY_all 09:40-15:45", 5, 580, 945}};
static const int NW = sizeof(W) / sizeof(W[0]);
static bool in_win(int m, const Win& w) { return w.from <= w.to ? (m >= w.from && m < w.to) : (m >= w.from || m < w.to); }
static const int NX = 6; static const char* XN[NX] = {"mm", "r1", "r2", "r3", "tr05", "mmbe"};

struct Cand { int day, tf, side, rank, regm, entm; bool ctx, gap; long entT, exT[NX]; double pts[NX], R, risk_pts; };

// exit simulation on the mirrored 1m path (always "long"); returns exit time + points net of cost
static void sim(const std::vector<Bar>& m, size_t e, double entry, double stop0, double tgt_mm, long flatT, Cand& c) {
    const double R = entry - stop0;
    for (int x = 0; x < NX; ++x) {
        double stop = stop0, tgt = x == 0 || x == 5 ? tgt_mm : x == 1 ? entry + R : x == 2 ? entry + 2 * R : x == 3 ? entry + 3 * R : INFINITY;
        bool in = false; double fill = entry, best = -INFINITY, out = NAN; long ot = 0;
        for (size_t i = e; i < m.size(); ++i) {
            const Bar& b = m[i];
            if (b.t + 60 > flatT) { if (in) { out = m[i - 1].c; ot = m[i - 1].t; } break; }
            double p[4] = {b.o, b.c >= b.o ? b.l : b.h, b.c >= b.o ? b.h : b.l, b.c};
            double prev = p[0];
            if (!in) { if (b.o >= entry) { in = true; fill = b.o; } }
            else { if (b.o <= stop) { out = b.o; ot = b.t; break; } if (b.o >= tgt) { out = b.o; ot = b.t; break; } }
            for (int k = 1; k < 4 && std::isnan(out); ++k) {
                double a = prev, z = p[k]; prev = z;
                if (!in) { if (a < entry && z >= entry) { in = true; fill = entry; a = entry; } else continue; }
                if (z > a) { if (z >= tgt) { out = tgt; ot = b.t; } }
                else if (z < a) { if (z <= stop) { out = stop; ot = b.t; } }
            }
            if (!std::isnan(out)) break;
            if (in) {   // bar completed in the trade
                best = std::max(best, b.h);
                if (x == 4) stop = std::max(stop, best - 0.5 * R);
                if (x == 5 && b.c >= entry + R) stop = std::max(stop, entry);
            }
        }
        if (std::isnan(out)) { c.pts[x] = 0; c.exT[x] = 0; continue; }   // never filled before flat (cannot happen: entry bar triggers)
        c.pts[x] = out - fill - COST; c.exT[x] = ot;
    }
}

// RETEST=1 (2026-11-09, founder: "test with a retest entry and smaller target instead"). NY session only. Entry E × target T variants:
//   E brk   = the stop at the break (baseline, as above)
//     rt0_15 / rt0_30 = after the break, a buy limit at the break level (the pause high), valid 15 / 30 minutes
//     rt25_15 = limit 25 % of the way back into the flag (high − 0.25 × (high − flag low)), 15 minutes
//     rt50_15 = limit at the middle of the flag, 15 minutes
//   a limit fills only when price trades 1 tick THROUGH it (fill at the limit, or at a bar open beyond it); it is cancelled if price reaches
//   the target level first (the move left without us) or the time runs out. Stop = the flag low − 1 tick at the break, for every E.
//   T r0.5 r1 r1.5 r2 (k × R from the fill) · pole0.25 pole0.5 (k × the pole from the fill) · pt10 pt20 (points from the fill) · mm (top + pole)
static const int NE = 5, NT = 9, NV = NE * NT;
static const char* EN_LIMIT[NE] = {"brk", "rt0_15", "rt0_30", "rt25_15", "rt50_15"};
// RETEST=close (2026-11-09, founder: "test retest with a candle close back above the break"): after the break, price comes back to the
// break level (a 1m low <= the pause high; the break bar closing at/below it counts), then a candle CLOSES back above the pause high →
// enter at the next 1m bar's open. Cancelled if price trades through the flag-low stop first, or the time runs out. E:
//   brk (baseline) · c1_fl15 = 1m close, stop flag low, 15 min · c1_rl15 = 1m close, stop = the retest low − 1 tick, 15 min ·
//   c1_fl30 = 1m close, flag-low stop, 30 min · cT_fl30 = the flag's chart-bar close (tf minutes), flag-low stop, 30 min · cT_rl30 = chart
//   close, retest-low stop, 30 min. Targets as above, measured from the fill (mm = top + pole).
static const char* EN_CLOSE[NE] = {"brk", "c1_fl15", "c1_rl15", "c1_fl30", "cT_fl30"};
static const char* const* EN = EN_LIMIT;
static const char* TN[NT] = {"r0.5", "r1", "r1.5", "r2", "pole0.25", "pole0.5", "pt10", "pt20", "mm"};
struct RV { long fT = 0, exT = 0; float pts = 0, R = 0; };
static RV walk(const std::vector<Bar>& m, size_t i0, double top, double flow, double H, double Mp, long flatT, int e, int t) {
    RV r; const double stop = flow - TICK;
    const bool lim = e > 0; const int valid = e == 2 ? 30 : 15;
    const double lvl = e == 0 ? top + TICK : e <= 2 ? top : e == 3 ? top - 0.25 * (top - flow) : top - 0.5 * (top - flow);
    if (lim && lvl - TICK <= stop) return r;
    auto tdist = [&](double fill) { double R = fill - stop; switch (t) { case 0: return 0.5 * R; case 1: return R; case 2: return 1.5 * R; case 3: return 2 * R;
        case 4: return 0.25 * Mp; case 5: return 0.5 * Mp; case 6: return 10.0; case 7: return 20.0; default: return H + Mp - fill; } };
    const double miss = lvl + tdist(lvl);
    const long validT = m[i0].t + valid * 60;
    bool armed = !lim, in = false; double fill = 0, tgt = 0, out = NAN; long ot = 0;
    auto enter = [&](double px, long t_) { in = true; fill = px; tgt = px + tdist(px); r.fT = t_; };
    for (size_t i = i0; i < m.size(); ++i) {
        const Bar& b = m[i];
        if (b.t + 60 > flatT) { if (in) { out = m[i - 1].c; ot = m[i - 1].t; } break; }
        if (!in && lim && i > i0 && b.t >= validT) return r;
        double p[4] = {b.o, b.c >= b.o ? b.l : b.h, b.c >= b.o ? b.h : b.l, b.c};
        if (i > i0) {   // bar open
            if (in) { if (b.o <= stop) { out = b.o; ot = b.t; break; } if (b.o >= tgt) { out = b.o; ot = b.t; break; } }
            else if (!lim) { if (b.o >= lvl) enter(b.o, b.t); }
            else { if (b.o >= miss) return r; if (b.o <= lvl - TICK) { enter(std::max(b.o, stop + TICK), b.t); if (b.o <= stop) { out = b.o; ot = b.t; break; } } }
        }
        double prev = p[0];
        for (int k = 1; k < 4 && std::isnan(out); ++k) {
            double a = prev, z = p[k]; prev = z;
            if (!in) {
                if (!lim) { if (a < lvl && z >= lvl) { enter(lvl, b.t); a = lvl; } else continue; }
                else {
                    if (!armed) { if (z > top) { armed = true; a = top; if (z >= miss) return r; } continue; }   // the break happens on this leg
                    if (z > a) { if (z >= miss) return r; continue; }
                    if (z < a && z <= lvl - TICK) { enter(lvl, b.t); a = lvl; } else continue;
                }
            }
            if (z > a) { if (z >= tgt) { out = tgt; ot = b.t; } }
            else if (z < a) { if (z <= stop) { out = stop; ot = b.t; } }
        }
        if (!std::isnan(out)) break;
    }
    if (!in || std::isnan(out)) { r.fT = 0; return r; }
    r.exT = ot; r.pts = (float)(out - fill - COST); r.R = (float)(fill - stop); return r;
}

static RV walk_close(const std::vector<Bar>& m, size_t i0, double top, double flow, double H, double Mp, long flatT, long t0, int tf, int e, int t) {
    RV r; const double stop0 = flow - TICK;
    const int valid = e == 1 || e == 2 ? 15 : 30; const bool chart = e == 4, rl = e == 2;
    const long validT = m[i0].t + valid * 60;
    bool touched = m[i0].c <= top; double rlow = touched ? m[i0].l : INFINITY;
    size_t fi = 0;
    for (size_t i = i0 + 1; i < m.size(); ++i) {
        const Bar& b = m[i]; if (b.t + 60 > flatT || b.t >= validT) return r;
        if (b.l <= stop0) return r;                       // the setup failed before confirming
        if (b.l <= top) { touched = true; }
        if (touched) rlow = std::min(rlow, b.l);
        const bool barEnd = !chart || ((b.t - t0) / 60) % tf == tf - 1;
        if (touched && barEnd && b.c > top) { fi = i + 1; break; }
    }
    if (!fi || fi >= m.size() || m[fi].t + 60 > flatT) return r;
    const double stop = rl ? std::min(rlow - TICK, m[fi].o - TICK) : stop0;
    double fill = m[fi].o; if (fill <= stop) return r;
    const double R = fill - stop;
    double tgt; switch (t) { case 0: tgt = fill + 0.5 * R; break; case 1: tgt = fill + R; break; case 2: tgt = fill + 1.5 * R; break; case 3: tgt = fill + 2 * R; break;
        case 4: tgt = fill + 0.25 * Mp; break; case 5: tgt = fill + 0.5 * Mp; break; case 6: tgt = fill + 10; break; case 7: tgt = fill + 20; break; default: tgt = H + Mp; }
    if (tgt <= fill) return r;
    double out = NAN; long ot = 0;
    for (size_t i = fi; i < m.size(); ++i) {
        const Bar& b = m[i];
        if (b.t + 60 > flatT) { out = m[i - 1].c; ot = m[i - 1].t; break; }
        if (i > fi) { if (b.o <= stop) { out = b.o; ot = b.t; break; } if (b.o >= tgt) { out = b.o; ot = b.t; break; } }
        double p[4] = {b.o, b.c >= b.o ? b.l : b.h, b.c >= b.o ? b.h : b.l, b.c}; double prev = p[0];
        for (int k = 1; k < 4 && std::isnan(out); ++k) { double a = prev, z = p[k]; prev = z;
            if (z > a && z >= tgt) { out = tgt; ot = b.t; } else if (z < a && z <= stop) { out = stop; ot = b.t; } }
        if (!std::isnan(out)) break;
    }
    if (std::isnan(out)) return r;
    r.fT = m[fi].t; r.exT = ot; r.pts = (float)(out - fill - COST); r.R = (float)R; return r;
}

int main(int argc, char** argv) {
    const char* cache = argc > 1 ? argv[1] : "data/edge_lab/cache/NQ.csv";
    const std::string outdir = argc > 2 ? argv[2] : "research/programs/out/flag_all_grid";
    std::vector<Bar> all; all.reserve(5400000);
    { FILE* f = std::fopen(cache, "r"); if (!f) { std::perror(cache); return 1; } char ln[256];
      while (std::fgets(ln, sizeof ln, f)) { Bar b; if (std::sscanf(ln, "%ld,%lf,%lf,%lf,%lf,%lf", &b.t, &b.o, &b.h, &b.l, &b.c, &b.v) == 6) all.push_back(b); }
      std::fclose(f); }
    std::fprintf(stderr, "%zu bars\n", all.size());
    // RTH stats per date
    struct Rth { double h = -INFINITY, l = INFINITY, c = NAN; long end = 0; };
    std::map<int, Rth> rth;
    for (const Bar& b : all) { int m = mod(b.t); if (m >= 570 && m < 960) { Rth& r = rth[ymd(b.t)]; r.h = std::max(r.h, b.h); r.l = std::min(r.l, b.l); r.c = b.c; r.end = b.t; } }
    std::vector<int> rd; std::vector<Rth> rv; for (auto& [d, r] : rth) if (r.end && r.h - r.l > 0) { rd.push_back(d); rv.push_back(r); }
    std::vector<Cand> C;
    const bool RETEST = std::getenv("RETEST") != nullptr; std::vector<std::vector<RV>> RVS;
    const bool RCLOSE = RETEST && std::string(std::getenv("RETEST")) == "close"; if (RCLOSE) EN = EN_CLOSE;
    std::map<int, std::set<int>> sessDays;   // sess → days with data
    for (int si = 0; si < NS; ++si) {
        if (RETEST && si != 5) continue;
        const Sess& ss = S[si];
        // group bars into instances
        std::map<long, std::vector<Bar>> inst;
        for (const Bar& b : all) { int m = mod(b.t); int off = (m - ss.start + 1440) % 1440; if (off >= ss.len) continue;
            long day0 = b.t - b.t % 86400 - (m < ss.start ? 86400 : 0); inst[day0].push_back(b); }
        for (auto& [day0, M1] : inst) {
            if (M1.size() < (size_t)std::min(40, ss.len / 2)) continue;
            const int day = ymd(day0); const long t0 = day0 + ss.start * 60, flatT = t0 + ss.len * 60;
            // prior completed RTH: ends before t0
            int k = (int)(std::upper_bound(rd.begin(), rd.end(), day) - rd.begin()) - 1;
            while (k >= 0 && rv[k].end >= t0) --k;
            if (k < 14) continue;
            double atr = 0; for (int j = k - 13; j <= k; ++j) atr += rv[j].h - rv[j].l; atr /= 14;
            const double pc = rv[k].c, ph = rv[k].h, pl = rv[k].l;
            sessDays[si].insert(day);
            const int sideGap = M1[0].o > pc ? 1 : M1[0].o < pc ? -1 : 0;
            for (int side : {1, -1}) {
                std::vector<Bar> m(M1); if (side < 0) for (Bar& b : m) { double h = b.h; b.o = -b.o; b.c = -b.c; b.h = -b.l; b.l = -h; }
                // 1m context: session open, VWAP, hi/lo → loose / strict per 1m bar
                std::vector<char> loose(m.size()), strict(m.size()); { double pv = 0, vv = 0, hi = -INFINITY, lo = INFINITY, so = m[0].o;
                    for (size_t i = 0; i < m.size(); ++i) { const Bar& b = m[i]; double tp = (b.h + b.l + b.c) / 3; pv += tp * b.v; vv += b.v; double vw = vv > 0 ? pv / vv : b.c;
                        hi = std::max(hi, b.h); lo = std::min(lo, b.l); loose[i] = b.c > so && b.c > vw; strict[i] = loose[i] && hi > lo && (b.c - so) / (hi - lo) >= 0.55; } }
                std::map<long, size_t> m1ix; for (size_t i = 0; i < m.size(); ++i) m1ix[m[i].t] = i;
                const double lv[3] = {m[0].o, side * ph, side * pl};
                for (int tf = 1; tf <= 5; ++tf) {
                    std::vector<Bar> cb; std::vector<size_t> lastm1;   // chart bars + index of their last 1m bar
                    for (size_t i = 0; i < m.size(); ++i) { long slot = t0 + (m[i].t - t0) / (60 * tf) * (60 * tf);
                        if (cb.empty() || cb.back().t != slot) { cb.push_back({slot, m[i].o, m[i].h, m[i].l, m[i].c, m[i].v}); lastm1.push_back(i); }
                        else { Bar& z = cb.back(); z.h = std::max(z.h, m[i].h); z.l = std::min(z.l, m[i].l); z.c = m[i].c; z.v += m[i].v; lastm1.back() = i; } }
                    const size_t n = cb.size(); if (n < 8) continue;
                    std::vector<double> e9(n), e20(n); for (size_t i = 0; i < n; ++i) { e9[i] = i ? e9[i - 1] + (cb[i].c - e9[i - 1]) * 2 / 10.0 : cb[i].c; e20[i] = i ? e20[i - 1] + (cb[i].c - e20[i - 1]) * 2 / 21.0 : cb[i].c; }
                    std::set<long> seen; std::vector<size_t> tops;
                    struct FL { long poleStart, endT, entT; bool forming; };
                    std::vector<FL> fls;
                    double lod = INFINITY; long lodBar = -1; double sumr = 0;
                    for (size_t r = 0; r < 4 && r < n; ++r) sumr += cb[r].h - cb[r].l;
                    for (size_t r = 0; r < 4 && r < n; ++r) if (cb[r].l < lod) { lod = cb[r].l; lodBar = r; }
                    for (size_t q = 4; q < n; ++q) {
                        if (cb[q].l < lod) { lod = cb[q].l; lodBar = q; }
                        sumr += cb[q].h - cb[q].l;
                        const int minute = (int)((cb[q].t - t0) / 60) + tf;
                        if (minute < 10) continue;
                        if (cb[q].t + tf * 60 >= flatT) break;
                        const double ar = sumr / (q + 1);
                        for (int F = 1; F <= 12; ++F) {
                            if ((long)q - F < 2) break; const size_t h = q - F;
                            if (seen.count(cb[h].t)) continue;
                            const double H = cb[h].h;
                            long l = -1; double L = INFINITY; for (long r = std::max(0L, (long)h - 30); r <= (long)h - 2; ++r) if (cb[r].l < L) { L = cb[r].l; l = r; }
                            if (l < 0) continue; bool ok = true; for (long r = l; r < (long)h; ++r) if (cb[r].h > H) { ok = false; break; } if (!ok) continue;
                            const double Mp = H - L; if (Mp < 1.5 * ar || Mp < 0.05 * atr) continue;
                            const double tol = 0.1 * Mp; double fl = INFINITY, fh = -INFINITY; bool dead = false;
                            for (size_t r = h + 1; r <= q; ++r) { fl = std::min(fl, cb[r].l); fh = std::max(fh, cb[r].h); if (cb[r].h > H + tol || cb[r].c < H - 0.6 * Mp) dead = true; }
                            if (dead) continue;
                            const double pull = (H - fl) / Mp; if (pull < 0.02 || pull > 0.70 || fh - fl > 0.8 * Mp) continue;
                            bool dup = false; for (const FL& g : fls) if (g.poleStart == cb[l].t && ((g.endT >= cb[q].t && g.forming) || (g.entT && g.entT > cb[q].t))) { dup = true; break; }
                            if (dup) continue;
                            seen.insert(cb[h].t);
                            // rank
                            const size_t c1 = lastm1[q];
                            bool k1 = Mp >= 0.4 * atr, k2 = strict[c1], k3 = false; for (double x : lv) if (x > L && x < H) k3 = true;
                            bool k4 = true; for (size_t t : tops) if ((long)t > lodBar && t < h) k4 = false;
                            int flips = 0, last = 0; for (size_t r = 1; r <= q; ++r) { int sg = e9[r] > e20[r] ? 1 : e9[r] < e20[r] ? -1 : 0; if (sg && last && sg != last && (long)r > (long)q - 20) ++flips; if (sg) last = sg; }
                            bool k5 = flips < 2, k6 = pull >= 0.15;
                            const int rank = k1 + k2 + k3 + k4 + k5 + k6;
                            tops.push_back(h);
                            // follow on 1m
                            const double top = std::max(H, fh); double flow = fl; int nb = 0; long entT = 0; size_t ei = 0; bool forming = true; long endT = cb[q].t;
                            const long qEnd = cb[q].t + tf * 60;
                            auto it = m1ix.lower_bound(qEnd);
                            for (size_t i = it == m1ix.end() ? m.size() : it->second; i < m.size(); ++i) {
                                const Bar& b = m[i]; if (b.t + 60 > flatT) break;
                                if (b.h > top) { entT = b.t; ei = i; forming = false; endT = b.t; break; }
                                flow = std::min(flow, b.l);
                                if (((b.t - t0) / 60) % tf == tf - 1) { ++nb; endT = b.t; if (b.c < H - 0.5 * Mp) { forming = false; break; } if (nb + F >= 12) { forming = false; break; } }
                            }
                            fls.push_back({cb[l].t, endT, entT, forming});
                            if (entT) {
                                Cand c{}; c.day = day; c.tf = tf; c.side = side; c.rank = rank; c.regm = mod(cb[q].t + tf * 60); c.entm = mod(entT);
                                c.ctx = loose[c1]; c.gap = sideGap == side; c.entT = entT;
                                const double entry = top + TICK, stop = flow - TICK; c.risk_pts = entry - stop; c.R = c.risk_pts;
                                sim(m, ei, entry, stop, H + Mp, flatT, c);
                                // a session index: encode sess in tf high bits via day? keep a separate field through side*? → store sess in rank's upper bits
                                c.rank |= si << 8;
                                if (RETEST) { std::vector<RV> v(NV); for (int e = 0; e < NE; ++e) for (int t = 0; t < NT; ++t) v[e * NT + t] = (RCLOSE && e > 0) ? walk_close(m, ei, top, flow, H, Mp, flatT, t0, tf, e, t) : walk(m, ei, top, flow, H, Mp, flatT, e, t);
                                    c.risk_pts = c.risk_pts; RVS.push_back(std::move(v)); }
                                C.push_back(c);
                            }
                            break;
                        }
                    }
                }
            }
        }
        std::fprintf(stderr, "%s: %zu sessions, candidates so far %zu\n", ss.name, sessDays[si].size(), C.size());
    }
    // ---------- grid ----------
    if (RETEST) {
        std::vector<size_t> ix(C.size()); for (size_t i = 0; i < ix.size(); ++i) ix[i] = i;
        std::sort(ix.begin(), ix.end(), [&](size_t a, size_t b) { return C[a].day != C[b].day ? C[a].day < C[b].day : C[a].entT < C[b].entT; });
        std::string mk = "mkdir -p " + outdir; if (std::system(mk.c_str())) {}
        FILE* fc = std::fopen((outdir + (RCLOSE ? "/retest_close_cells.csv" : "/retest_cells.csv")).c_str(), "w");
        std::fprintf(fc, "window,tf,side,rank_min,max_trades,entry,target,green_stop,sessions,trades,trades_per_session,fill_rate,win_rate,pf,avg_R,pts_total,pts_per_session,max_dd_pts,t_daily,r_1019,r_2024,r_2526,pps_1019,pps_2024,pps_2526,pos_years");
        for (int y = 2010; y <= 2026; ++y) std::fprintf(fc, ",y%d", y); std::fprintf(fc, "\n");
        FILE* fr = std::fopen((outdir + (RCLOSE ? "/retest_close_report.txt" : "/retest_report.txt")).c_str(), "w");
        std::fprintf(fr, "flag_all_grid RETEST — NY 'all flags', retest entries × smaller targets, NQ 1m %d-%d, cost 0.25 pt, points per 1 NQ\n", C.front().day, C.back().day);
        std::fprintf(fr, "R = net points / risk at the fill. Eras: 2010-19 | 2020-24 | 2025-26.\n\n");
        const std::set<int>& sd = sessDays[5]; std::vector<int> days(sd.begin(), sd.end());
        static const char* SM[3] = {"both", "ctx", "gap"};
        struct Cell { int w, tf, sm, rk, nmax, v, gs; double rr[3], pps[3], tot, dd, t, pf, wr, avgR, tps, fr; int trades, posy; std::map<int, double> yr; std::map<int, int> ys; };
        std::vector<Cell> cells;
        // RAW: every NY 09:40-10:30 flag (one per break, smallest chart), each entry × target
        {
            std::fprintf(fr, "RAW — every flag that breaks 09:40-10:30 (one per break: smallest chart), no cap, overlaps allowed\n");
            std::fprintf(fr, "  %-8s %-9s %8s %6s %6s | avg R 2010-19 2020-24 2025-26 | win%% by era\n", "entry", "target", "filled", "fill%", "win%");
            std::set<std::tuple<int, int, long>> seen; std::vector<size_t> uq;
            std::vector<size_t> byTf(ix); std::stable_sort(byTf.begin(), byTf.end(), [&](size_t a, size_t b) { return C[a].tf < C[b].tf; });
            for (size_t k : byTf) { const Cand& c = C[k]; if (c.entm < 580 || c.entm >= 630) continue; if (seen.insert({c.day, c.side, c.entT}).second) uq.push_back(k); }
            for (int v = 0; v < NV; ++v) { double sR[3] = {}; int n[3] = {}, w[3] = {}, f = 0;
                for (size_t k : uq) { const RV& r = RVS[k][v]; if (!r.fT) continue; ++f; int y = C[k].day / 10000, e = y < 2020 ? 0 : y < 2025 ? 1 : 2; sR[e] += r.pts / r.R; ++n[e]; w[e] += r.pts > 0; }
                int N = n[0] + n[1] + n[2], W = w[0] + w[1] + w[2];
                std::fprintf(fr, "  %-8s %-9s %8d %5.0f%% %5.0f%% | %+.3f %+.3f %+.3f | %.0f %.0f %.0f\n", EN[v / NT], TN[v % NT], f, 100.0 * f / uq.size(), N ? 100.0 * W / N : 0,
                             n[0] ? sR[0] / n[0] : 0, n[1] ? sR[1] / n[1] : 0, n[2] ? sR[2] / n[2] : 0, n[0] ? 100.0 * w[0] / n[0] : 0, n[1] ? 100.0 * w[1] / n[1] : 0, n[2] ? 100.0 * w[2] / n[2] : 0); }
            std::fprintf(fr, "  (%zu breaks)\n\n", uq.size());
        }
        const int WIN[3] = {7, 8, 11};   // NY_open, NY_am, NY_all
        for (int wi : WIN) {
            const Win& w = W[wi]; std::vector<size_t> cw; for (size_t k : ix) if (in_win(C[k].entm, w)) cw.push_back(k);
            for (int tf = 0; tf <= 5; ++tf) for (int sm = 0; sm < 3; ++sm) for (int rk : {0, 3, 4, 5}) {
                std::vector<size_t> cf; for (size_t k : cw) { const Cand& c = C[k]; if (tf && c.tf != tf) continue; if (sm == 1 && !c.ctx) continue; if (sm == 2 && !c.gap) continue; if ((c.rank & 255) < rk) continue; cf.push_back(k); }
                for (int v = 0; v < NV; ++v) {
                    // order by fill time within the day
                    std::vector<size_t> cv; for (size_t k : cf) if (RVS[k][v].fT && in_win(mod(RVS[k][v].fT), w)) cv.push_back(k);
                    std::stable_sort(cv.begin(), cv.end(), [&](size_t a, size_t b) { return C[a].day != C[b].day ? C[a].day < C[b].day : RVS[a][v].fT < RVS[b][v].fT; });
                    for (int nmax = 1; nmax <= 3; ++nmax) for (int gs = 0; gs < 2; ++gs) {
                        std::map<int, double> dayp; int trades = 0, wins = 0; double gw = 0, gl = 0, sR = 0, eR[3] = {}; int eN[3] = {};
                        size_t i = 0;
                        while (i < cv.size()) { const int d = C[cv[i]].day; int taken = 0; long busy = 0; bool green = false; double dp = 0;
                            for (; i < cv.size() && C[cv[i]].day == d; ++i) { const RV& r = RVS[cv[i]][v];
                                if (taken >= nmax || (gs && green) || r.fT <= busy) continue;
                                ++taken; busy = r.exT; dp += r.pts; ++trades; sR += r.pts / r.R; int e = d / 10000 < 2020 ? 0 : d / 10000 < 2025 ? 1 : 2; eR[e] += r.pts / r.R; ++eN[e];
                                if (r.pts > 0) { ++wins; gw += r.pts; green = true; } else gl -= r.pts; }
                            if (taken) dayp[d] = dp; }
                        Cell ce{}; ce.w = wi; ce.tf = tf; ce.sm = sm; ce.rk = rk; ce.nmax = nmax; ce.v = v; ce.gs = gs; ce.trades = trades;
                        double eq = 0, pk = 0, dd = 0, sum = 0, sq = 0; int ns = 0; double ep[3] = {}; int en[3] = {};
                        for (int d : days) { auto it = dayp.find(d); double p = it == dayp.end() ? 0 : it->second; eq += p; pk = std::max(pk, eq); dd = std::max(dd, pk - eq); sum += p; sq += p * p; ++ns;
                            int y = d / 10000; ce.yr[y] += p; ce.ys[y]++; int e = y < 2020 ? 0 : y < 2025 ? 1 : 2; ep[e] += p; en[e]++; }
                        double mu = ns ? sum / ns : 0, s2 = ns > 1 ? std::sqrt(std::max(0.0, sq / ns - mu * mu)) : 0;
                        ce.tot = sum; ce.dd = dd; ce.t = s2 > 0 ? mu / s2 * std::sqrt((double)ns) : 0;
                        for (int e = 0; e < 3; ++e) { ce.pps[e] = en[e] ? ep[e] / en[e] : 0; ce.rr[e] = eN[e] ? eR[e] / eN[e] : 0; }
                        ce.pf = gl > 0 ? gw / gl : 0; ce.wr = trades ? (double)wins / trades : 0; ce.avgR = trades ? sR / trades : 0; ce.tps = ns ? (double)trades / ns : 0;
                        ce.fr = cf.empty() ? 0 : (double)cv.size() / cf.size(); for (auto& [y, p] : ce.yr) if (y >= 2011 && p > 0) ++ce.posy;
                        std::fprintf(fc, "\"%s\",%s,%s,%d,%d,%s,%s,%d,%d,%d,%.3f,%.3f,%.3f,%.3f,%.4f,%.1f,%.3f,%.1f,%.2f,%.4f,%.4f,%.4f,%.3f,%.3f,%.3f,%d", w.name, tf ? std::to_string(tf).c_str() : "any", SM[sm], rk, nmax,
                                     EN[v / NT], TN[v % NT], gs, ns, trades, ce.tps, ce.fr, ce.wr, ce.pf, ce.avgR, sum, mu, dd, ce.t, ce.rr[0], ce.rr[1], ce.rr[2], ce.pps[0], ce.pps[1], ce.pps[2], ce.posy);
                        for (int y = 2010; y <= 2026; ++y) std::fprintf(fc, ",%.1f", ce.yr.count(y) ? ce.yr[y] : 0.0); std::fprintf(fc, "\n");
                        cells.push_back(std::move(ce));
                    }
                }
            }
        }
        std::fclose(fc);
        auto desc = [&](const Cell& c) { char b[200]; std::snprintf(b, sizeof b, "%-20.20s tf=%-3s %-4s rk>=%d max=%d %-7s %-8s gs=%d", W[c.w].name, c.tf ? std::to_string(c.tf).c_str() : "any", SM[c.sm], c.rk, c.nmax, EN[c.v / NT], TN[c.v % NT], c.gs); return std::string(b); };
        auto line = [&](const Cell& c) { std::fprintf(fr, "  %s | tr/s %.2f fill %.0f%% WR %.0f%% PF %.2f | R/tr %+.3f %+.3f %+.3f | pts/s %+.2f %+.2f %+.2f | tot %+.0f DD %.0f t %.1f +yrs %d/16\n",
            desc(c).c_str(), c.tps, 100 * c.fr, 100 * c.wr, c.pf, c.rr[0], c.rr[1], c.rr[2], c.pps[0], c.pps[1], c.pps[2], c.tot, c.dd, c.t, c.posy); };
        std::fprintf(fr, "PLAIN AUTOMATION, NY_open 09:40-10:30, any chart, both sides, no rank, no green stop — every entry × target, 1 and 2 trades a day\n");
        for (const Cell& c : cells) if (c.w == 7 && c.tf == 0 && c.sm == 0 && c.rk == 0 && c.gs == 0 && c.nmax <= 2) line(c);
        std::fprintf(fr, "\nBEST TARGET PER ENTRY (NY_open, any chart, both sides, no rank, 2 trades, no green stop) — already shown above; GAP SIDE version:\n");
        for (const Cell& c : cells) if (c.w == 7 && c.tf == 0 && c.sm == 2 && c.rk == 0 && c.gs == 0 && c.nmax == 2) line(c);
        int k3 = 0, n3 = 0; for (const Cell& c : cells) if (c.tps >= 0.3) { ++n3; if (c.rr[0] > 0 && c.rr[1] > 0 && c.rr[2] > 0) ++k3; }
        std::fprintf(fr, "\nCells with R/trade > 0 in all three eras (>= 0.3 trades/session): %d of %d\n", k3, n3);
        { std::vector<const Cell*> v; for (const Cell& c : cells) if (c.tps >= 0.3) v.push_back(&c);
          std::sort(v.begin(), v.end(), [](const Cell* a, const Cell* b) { return a->rr[0] > b->rr[0]; });
          std::fprintf(fr, "\nSELECTED ON 2010-19 R/trade ONLY (top 25, >= 0.3 trades/session) → 2020-24, 2025-26 afterwards\n");
          for (size_t i = 0; i < std::min<size_t>(25, v.size()); ++i) line(*v[i]);
          std::sort(v.begin(), v.end(), [](const Cell* a, const Cell* b) { return a->t > b->t; });
          std::fprintf(fr, "\nTOP 25 BY FULL-PERIOD t (in-sample ceiling, not a result)\n");
          for (size_t i = 0; i < std::min<size_t>(25, v.size()); ++i) line(*v[i]); }
        // walk-forward over every retest cell: each year the cell with the best t of earlier yearly R per session
        for (int only : {-1, 1}) {   // -1 = every cell, 1 = retest entries only
            std::fprintf(fr, "\nWALK-FORWARD %s — each year trades the cell with the best t over earlier years (yearly pts/session, >= 0.3 trades/session)\n", only < 0 ? "ALL CELLS" : "RETEST ENTRIES ONLY");
            double tot = 0, eq = 0, pk = 0, dd = 0; int ns = 0; double e2[3] = {}; int n2[3] = {};
            for (int Y = 2013; Y <= 2026; ++Y) { const Cell* best = nullptr; double bt = 0;
                for (const Cell& c : cells) { if (only > 0 && c.v < NT) continue; if (c.tps < 0.3) continue; std::vector<double> ys;
                    for (auto& [y, p] : c.yr) if (y < Y && c.ys.at(y) > 20) ys.push_back(p / c.ys.at(y)); if (ys.size() < 2) continue;
                    double mu = 0, sq = 0; for (double a : ys) mu += a; mu /= ys.size(); for (double a : ys) sq += (a - mu) * (a - mu);
                    double sdv = std::sqrt(sq / (ys.size() - 1)), t = sdv > 0 ? mu / sdv * std::sqrt((double)ys.size()) : 0; if (mu > 0 && t > bt) { bt = t; best = &c; } }
                double p = best && best->yr.count(Y) ? best->yr.at(Y) : 0; int s = best && best->ys.count(Y) ? best->ys.at(Y) : 0;
                tot += p; eq += p; pk = std::max(pk, eq); dd = std::max(dd, pk - eq); ns += s; int e = Y < 2020 ? 0 : Y < 2025 ? 1 : 2; e2[e] += p; n2[e] += s;
                std::fprintf(fr, "  %d %+8.1f pts %+6.2f pts/sess ← %s\n", Y, p, s ? p / s : 0, best ? desc(*best).c_str() : "(stand aside)"); }
            std::fprintf(fr, "  TOTAL %+.0f pts over %d sessions, %+.2f pts/session | 2013-19 %+.2f  2020-24 %+.2f  2025-26 %+.2f pts/sess | year-end DD %.0f\n",
                         tot, ns, ns ? tot / ns : 0, n2[0] ? e2[0] / n2[0] : 0, n2[1] ? e2[1] / n2[1] : 0, n2[2] ? e2[2] / n2[2] : 0, dd);
        }
        std::fprintf(fr, "\n%zu cells, %zu NY breaks\n", cells.size(), C.size()); std::fclose(fr);
        std::fprintf(stderr, "wrote %s/retest_report.txt (%zu cells)\n", outdir.c_str(), cells.size());
        return 0;
    }
    std::sort(C.begin(), C.end(), [](const Cand& a, const Cand& b) { return a.day != b.day ? a.day < b.day : a.entT < b.entT; });
    // DUMP=<file> (2026-11-09): every NY flag that triggered 09:30-10:30, one row each, for checking against the page and per-day counts
    if (const char* dp = std::getenv("DUMP")) { FILE* fd = std::fopen(dp, "w");
        std::fprintf(fd, "day,tf,side,rank,reg_hhmm,entry_hhmm,risk_pts,mm_pts,r1_pts,mm_exit_hhmm\n");
        for (const Cand& c : C) if ((c.rank >> 8) == 5 && c.entm < 630)
            std::fprintf(fd, "%d,%d,%d,%d,%02d:%02d,%02d:%02d,%.2f,%.2f,%.2f,%02d:%02d\n", c.day, c.tf, c.side, c.rank & 255, c.regm / 60, c.regm % 60, c.entm / 60, c.entm % 60,
                         c.risk_pts, c.pts[0], c.pts[1], mod(c.exT[0]) / 60, mod(c.exT[0]) % 60);
        std::fclose(fd); }
    std::vector<int> years; for (int y = 2010; y <= 2026; ++y) years.push_back(y);
    std::string mk = "mkdir -p " + outdir; if (std::system(mk.c_str())) {}
    FILE* fc = std::fopen((outdir + "/cells.csv").c_str(), "w");
    std::fprintf(fc, "window,tf,side,rank_min,max_trades,exit,green_stop,sessions,trades,trades_per_session,win_rate,pf,avg_R,pts_total,pts_per_session,max_dd_pts,t_daily,pts_1019,pts_2024,pts_2526,pps_1019,pps_2024,pps_2526");
    for (int y : years) std::fprintf(fc, ",y%d", y); std::fprintf(fc, "\n");
    struct Cell { int w, tf, sm, rk, nmax, x, gs; double pps[3]; double tot, dd, t, pf, wr, avgR, tps; int trades, sess; std::map<int, double> yr; std::map<int, int> ysess; };
    std::vector<Cell> cells;
    // raw per-window baseline: every candidate, mean R (net), by era
    FILE* fr = std::fopen((outdir + "/report.txt").c_str(), "w");
    std::fprintf(fr, "flag_all_grid — every /flags 'all flags' shape, NQ 1m %d-%d, cost 0.25 pt/round trip, points per 1 NQ contract (×$20; MNQ ×$2)\n\n", C.empty() ? 0 : C.front().day, C.empty() ? 0 : C.back().day);
    std::fprintf(fr, "RAW: every triggered flag (no daily cap, overlaps allowed), mean net R by era, measured-move | 1R | trail 0.5R\n");
    for (int wi = 0; wi < NW; ++wi) {
        const Win& w = W[wi]; double s[3][3] = {}; int nn[3] = {};
        for (const Cand& c : C) { if ((c.rank >> 8) != w.sess || !in_win(c.entm, w)) continue; int y = c.day / 10000; int e = y < 2020 ? 0 : y < 2025 ? 1 : 2;
            s[e][0] += c.pts[0] / c.R; s[e][1] += c.pts[1] / c.R; s[e][2] += c.pts[4] / c.R; ++nn[e]; }
        std::fprintf(fr, "  %-26s", w.name); for (int e = 0; e < 3; ++e) std::fprintf(fr, "  %s n=%6d %+.3f %+.3f %+.3f", e == 0 ? "2010-19" : e == 1 ? "2020-24" : "2025-26", nn[e], nn[e] ? s[e][0] / nn[e] : 0, nn[e] ? s[e][1] / nn[e] : 0, nn[e] ? s[e][2] / nn[e] : 0);
        std::fprintf(fr, "\n");
    }
    std::fprintf(fr, "\n");
    for (int wi = 0; wi < NW; ++wi) {
        const Win& w = W[wi]; const std::set<int>& sd = sessDays[w.sess];
        std::vector<const Cand*> cw; for (const Cand& c : C) if ((c.rank >> 8) == w.sess && in_win(c.entm, w)) cw.push_back(&c);
        for (int tf = 0; tf <= 5; ++tf) for (int sm = 0; sm < 3; ++sm) for (int rk : {0, 3, 4, 5}) {
          std::vector<const Cand*> cf; for (const Cand* c : cw) { if (tf && c->tf != tf) continue; if (sm == 1 && !c->ctx) continue; if (sm == 2 && !c->gap) continue; if ((c->rank & 255) < rk) continue; cf.push_back(c); }
          for (int nmax = 1; nmax <= 3; ++nmax) for (int x = 0; x < NX; ++x) for (int gs = 0; gs < 2; ++gs) {
            std::map<int, double> dayp; int trades = 0, wins = 0; double gw = 0, gl = 0, sR = 0;
            size_t i = 0;
            while (i < cf.size()) {
                const int d = cf[i]->day; int taken = 0; long busy = 0; bool green = false; double dp = 0;
                for (; i < cf.size() && cf[i]->day == d; ++i) {
                    const Cand& c = *cf[i];
                    if (taken >= nmax || (gs && green) || c.entT <= busy || !c.exT[x]) continue;
                    ++taken; busy = c.exT[x]; double p = c.pts[x]; dp += p; ++trades; sR += p / c.R; if (p > 0) { ++wins; gw += p; green = true; } else gl -= p;
                }
                if (taken) dayp[d] = dp;
            }
            Cell ce{}; ce.w = wi; ce.tf = tf; ce.sm = sm; ce.rk = rk; ce.nmax = nmax; ce.x = x; ce.gs = gs; ce.trades = trades;
            double eq = 0, pk = 0, dd = 0, sum = 0, sq = 0; int ns = 0; double ep[3] = {}; int en[3] = {};
            for (int d : sd) { double p = dayp.count(d) ? dayp[d] : 0; eq += p; pk = std::max(pk, eq); dd = std::max(dd, pk - eq); sum += p; sq += p * p; ++ns;
                int y = d / 10000; ce.yr[y] += p; ce.ysess[y]++; int e = y < 2020 ? 0 : y < 2025 ? 1 : 2; ep[e] += p; en[e]++; }
            ce.sess = ns; ce.tot = sum; ce.dd = dd; double mu = ns ? sum / ns : 0, sd2 = ns > 1 ? std::sqrt(std::max(0.0, sq / ns - mu * mu)) : 0;
            ce.t = sd2 > 0 ? mu / sd2 * std::sqrt((double)ns) : 0; for (int e = 0; e < 3; ++e) ce.pps[e] = en[e] ? ep[e] / en[e] : 0;
            ce.pf = gl > 0 ? gw / gl : 0; ce.wr = trades ? (double)wins / trades : 0; ce.avgR = trades ? sR / trades : 0; ce.tps = ns ? (double)trades / ns : 0;
            static const char* SM[3] = {"both", "ctx", "gap"};
            std::fprintf(fc, "\"%s\",%s,%s,%d,%d,%s,%d,%d,%d,%.3f,%.3f,%.3f,%.4f,%.1f,%.3f,%.1f,%.2f,%.1f,%.1f,%.1f,%.3f,%.3f,%.3f", w.name, tf ? std::to_string(tf).c_str() : "any", SM[sm], rk, nmax, XN[x], gs, ns, trades, ce.tps, ce.wr, ce.pf, ce.avgR, sum, mu, dd, ce.t,
                         ep[0], ep[1], ep[2], ce.pps[0], ce.pps[1], ce.pps[2]);
            for (int y : years) std::fprintf(fc, ",%.1f", ce.yr.count(y) ? ce.yr[y] : 0.0); std::fprintf(fc, "\n");
            cells.push_back(std::move(ce));
          }
        }
    }
    std::fclose(fc);
    static const char* SM[3] = {"both", "ctx", "gap"};
    auto desc = [&](const Cell& c) { char b[160]; std::snprintf(b, sizeof b, "%-24s tf=%s %-4s rank>=%d max=%d %-4s gs=%d", W[c.w].name, c.tf ? std::to_string(c.tf).c_str() : "any", SM[c.sm], c.rk, c.nmax, XN[c.x], c.gs); return std::string(b); };
    auto line = [&](const Cell& c) { std::fprintf(fr, "  %s | tr/sess %.2f WR %.0f%% PF %.2f avgR %+.3f | pts/sess 10-19 %+.2f 20-24 %+.2f 25-26 %+.2f | total %+.0f DD %.0f t %.1f\n",
        desc(c).c_str(), c.tps, 100 * c.wr, c.pf, c.avgR, c.pps[0], c.pps[1], c.pps[2], c.tot, c.dd, c.t); };
    // per window: the default automated rule (any chart, both sides, rank 0, 1-3 trades, measured move, no green stop) + best by full t
    std::fprintf(fr, "PER WINDOW — plain automation (any chart, both sides, no rank, measured move): 1 / 2 / 3 trades a session\n");
    for (const Cell& c : cells) if (c.tf == 0 && c.sm == 0 && c.rk == 0 && c.x == 0 && c.gs == 0) line(c);
    std::fprintf(fr, "\nCELLS POSITIVE IN ALL THREE ERAS (pts/session > 0 in 2010-19, 2020-24, 2025-26) and >= 0.3 trades/session, by window — count / of\n");
    for (int wi = 0; wi < NW; ++wi) { int n = 0, k = 0; for (const Cell& c : cells) if (c.w == wi) { ++n; if (c.pps[0] > 0 && c.pps[1] > 0 && c.pps[2] > 0 && c.tps >= 0.3) ++k; } std::fprintf(fr, "  %-26s %5d / %d\n", W[wi].name, k, n); }
    // in-sample selection 2010-19 → out of sample
    std::fprintf(fr, "\nSELECTED ON 2010-19 ONLY (top 25 cells by 2010-19 pts/session, >= 0.3 trades/session) → what they did after (2020-24, 2025-26)\n");
    { std::vector<const Cell*> v; for (const Cell& c : cells) if (c.tps >= 0.3) v.push_back(&c);
      std::sort(v.begin(), v.end(), [](const Cell* a, const Cell* b) { return a->pps[0] > b->pps[0]; });
      for (size_t i = 0; i < std::min<size_t>(25, v.size()); ++i) line(*v[i]); }
    std::fprintf(fr, "\nTOP 30 BY FULL-PERIOD t (in-sample over everything — read as the ceiling of the grid, not a result)\n");
    { std::vector<const Cell*> v; for (const Cell& c : cells) if (c.tps >= 0.3) v.push_back(&c);
      std::sort(v.begin(), v.end(), [](const Cell* a, const Cell* b) { return a->t > b->t; });
      for (size_t i = 0; i < std::min<size_t>(30, v.size()); ++i) line(*v[i]); }
    // walk-forward: each year Y ≥ 2013 trade the cell with the best t over all earlier years (stand aside if its earlier mean ≤ 0)
    auto wf = [&](int wonly, const char* title) {
        std::fprintf(fr, "\nWALK-FORWARD %s — each year trades the cell with the best t over all earlier years (>= 0.3 trades/session)\n", title);
        double tot = 0, eq = 0, pk = 0, dd = 0; int ns = 0; double e2[3] = {}; int n2[3] = {};
        for (int Y = 2013; Y <= 2026; ++Y) {
            const Cell* best = nullptr; double bt = 0;
            for (const Cell& c : cells) { if (wonly >= 0 && c.w != wonly) continue; double s = 0, sq = 0; int n = 0;
                for (auto& [y, p] : c.yr) if (y < Y) { s += p; n += c.ysess.at(y); }
                int tr = 0; (void)tr; if (n < 200) continue; double tps = c.tps; if (tps < 0.3) continue;
                // t over earlier years from yearly sums is coarse; use mean/sd of yearly pts-per-session
                std::vector<double> ys; for (auto& [y, p] : c.yr) if (y < Y && c.ysess.at(y) > 20) ys.push_back(p / c.ysess.at(y));
                if (ys.size() < 2) continue; double mu = 0; for (double a : ys) mu += a; mu /= ys.size(); for (double a : ys) sq += (a - mu) * (a - mu);
                double sd = std::sqrt(sq / (ys.size() - 1)); double t = sd > 0 ? mu / sd * std::sqrt((double)ys.size()) : 0;
                if (mu > 0 && t > bt) { bt = t; best = &c; } }
            double p = best && best->yr.count(Y) ? best->yr.at(Y) : 0; int s = best && best->ysess.count(Y) ? best->ysess.at(Y) : 0;
            tot += p; eq += p; pk = std::max(pk, eq); dd = std::max(dd, pk - eq); ns += s; int e = Y < 2020 ? 0 : Y < 2025 ? 1 : 2; e2[e] += p; n2[e] += s;
            std::fprintf(fr, "  %d  %+8.1f pts  %4d sess  %+.2f pts/sess  ← %s\n", Y, p, s, s ? p / s : 0, best ? desc(*best).c_str() : "(stand aside)");
        }
        std::fprintf(fr, "  TOTAL %+.0f pts (= $%+.0f per NQ, $%+.0f per MNQ) over %d sessions, %+.2f pts/session, year-end DD %.0f pts | 2013-19 %+.2f  2020-24 %+.2f  2025-26 %+.2f pts/sess\n",
                     tot, tot * 20, tot * 2, ns, ns ? tot / ns : 0, dd, n2[0] ? e2[0] / n2[0] : 0, n2[1] ? e2[1] / n2[1] : 0, n2[2] ? e2[2] / n2[2] : 0);
    };
    wf(-1, "ALL WINDOWS");
    for (int wi = 0; wi < NW; ++wi) wf(wi, W[wi].name);
    std::fprintf(fr, "\n%zu cells, %zu triggered flags\n", cells.size(), C.size());
    std::fclose(fr);
    std::fprintf(stderr, "wrote %s/report.txt and cells.csv (%zu cells)\n", outdir.c_str(), cells.size());
}
