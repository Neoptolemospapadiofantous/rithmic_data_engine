// 2026-10-31 ema9_vwap_cross.cpp (founder: "test NQ 1m ema 9 cross over vwap only from 9:30 am to 11 am NY"). Fixed before the run:
//  SIGNAL  EMA9 of 1m closes (continuous across sessions, a chart's EMA) vs the session VWAP anchored 09:30 ET (typical price x volume).
//          A cross = EMA9 closes on the other side of VWAP than on the previous bar. The side at the 09:30 bar's close is the start
//          state; crosses count from the 09:31 bar to the 10:59 bar. Enter at the cross bar's close (market).
//  SIDE    FOLLOW (buy EMA9 crossing up through VWAP, sell the down cross) and FADE (the opposite)
//  EXIT    X1 to the opposite cross (EMA9 back across VWAP), at that bar's close
//          X2 stop = 10-bar swing extreme + 1 tick (min 1 pt), target 2R      X3 the same stop, target 1R
//          X4 stop 0.05 ATR, target 0.10 ATR (~15 / 30 pts at today's ATR)    X5 hold to 11:00, no stop
//          X6 X1 with the X2 swing stop as protection
//          every exit is flat at 11:00 (the open of the first bar >= 11:00). Stop first when one bar touches both.
//  FILTER  F0 every cross · F1 the first cross of the day only · F2 clean (no other cross in the previous 15 min) ·
//          F3 VWAP sloping the trade's way over the last 10 bars · F4 with the gap (09:30 open vs prior RTH close) · F5 F3 + F4
//  SLOT    entry 09:31-11:00 all · 09:31-10:00 · 10:00-10:30 · 10:30-11:00
// One position at a time per cell. Cost NQ 1.5 / ES 0.5 pts per round trip; gross points scaled to today's ATR (pnl / ATR that day x
// the latest ATR), then cost. CONTROL per trade: 5 random OTHER days, same minute, direction and exit (X1/X6: the same holding time;
// stops / targets the same distances in ATR) — twin = trade minus control. Periods 2010-15 | 2016-20 | 2021-24 | 2025-26.
// PASS (fixed before the run): n >= 150, net > 0 in all three 2010-24 periods AND 2025-26, twin > 0, and the same cell net > 0 on ES.
// Usage: ema9_vwap_cross [NQ|ES]. Read-only on data/edge_lab/cache. tday_min = minutes since 18:00 ET: 09:30 = 930, 10:00 = 960,
// 10:30 = 990, 11:00 = 1020.
// RESULT 2026-10-31: NQ looked positive here (first cross held to 11:00 +7.4 pts/trade) but this program charges the cost at TODAY's
// ATR after scaling, which understates it in 2010-20 by ~5x. Run through the readiness standard (research/ideas/ema9_vwap_first_*.json,
// out/ema9_vwap_first_readiness.md) it FAILS: walk-forward PF 1.05, t 0.9, live-cost PF 0.85, ES negative. Same bet as pd_mom_1000.
#include "research/meta.hpp"
#include <cstdio>
#include <random>
using namespace lab;
enum { NSIDE = 2, NX = 6, NW = 4, NF = 6 };
static const char* SIDEN[NSIDE] = {"FOLLOW", "FADE"};
static const char* XN[NX] = {"X1 to opposite cross", "X2 swing stop, 2R", "X3 swing stop, 1R", "X4 0.05/0.10 ATR", "X5 hold to 11:00", "X6 opp cross + swing stop"};
static const char* WN[NW] = {"09:31-11:00", "09:31-10:00", "10:00-10:30", "10:30-11:00"};
static const char* FN[NF] = {"F0 all", "F1 first cross", "F2 clean 15 min", "F3 VWAP slope", "F4 with gap", "F5 F3+F4"};
struct Acc { double s = 0, n = 0, w = 0, gw = 0, gl = 0, tw = 0, ny = 0, raw = 0, m[4] = {0, 0, 0, 0}, c[4] = {0, 0, 0, 0}; };
int main(int argc, char** argv) {
  const std::string sym = argc > 1 ? argv[1] : "NQ"; const double cost = sym == "ES" ? 0.5 : 1.5, tick = 0.25;
  const int T0 = 930, TEND = 1020;
  std::set<int> fomc; paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw("data/edge_lab/cache", sym, s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix);
  std::vector<int> good; for (size_t di = 0; di < s.days.size(); ++di) { const Day& d = s.days[di]; if (d.ok && !d.rollwin && d.atr > 0) good.push_back(di); }
  const double Anow = s.days[good.back()].atr;
  auto era = [](int y) { return y <= 2015 ? 0 : y <= 2020 ? 1 : y <= 2024 ? 2 : 3; };
  // one trade entered at the close of bar i in direction dir, exit x; hold = minutes to the opposite cross (X1/X6), stA/tgA in ATR for X4.
  // Returns gross points (NAN = no exit found); minsOut = minutes held.
  auto trade = [&](size_t i, int dir, int x, int hold, double A, int& minsOut) -> double {
    const double e = s.c[i]; const int di = s.day_of[i]; const int64_t t0 = s.t[i];
    double stD = INFINITY, tgD = INFINITY;
    if (x == 1 || x == 2 || x == 5) { double lo = 1e18, hi = -1e18; for (size_t j = i >= 9 ? i - 9 : 0; j <= i; ++j) { lo = std::min(lo, (double)s.l[j]); hi = std::max(hi, (double)s.h[j]); }
      stD = std::max(dir > 0 ? e - lo + tick : hi - e + tick, 1.0); if (x == 1) tgD = 2 * stD; if (x == 2) tgD = stD; }
    if (x == 3) { stD = 0.05 * A; tgD = 0.10 * A; }
    const int64_t tOpp = (x == 0 || x == 5) ? t0 + (int64_t)hold * 60 : INT64_MAX;
    for (size_t j = i + 1; j < s.size() && s.day_of[j] == di; ++j) { const int tm = tday_min(s.t[j]);
      if (tm >= TEND || tm < T0) { minsOut = (int)((s.t[j] - t0) / 60); return dir * (s.o[j] - e); }
      const double lo = dir > 0 ? s.l[j] : -s.h[j], hi = dir > 0 ? s.h[j] : -s.l[j], ee = dir * e;
      if (lo <= ee - stD) { minsOut = (int)((s.t[j] - t0) / 60); return -stD; }
      if (hi >= ee + tgD) { minsOut = (int)((s.t[j] - t0) / 60); return tgD; }
      if (s.t[j] >= tOpp) { minsOut = (int)((s.t[j] - t0) / 60); return dir * (s.c[j] - e); } }
    minsOut = 0; return NAN; };
  auto barAt = [&](int di, int tm) -> long { const Day& d = s.days[di]; for (int i = d.b0; i < d.b1; ++i) if (tday_min(s.t[i]) >= tm) return tday_min(s.t[i]) <= tm + 2 ? i : -1; return -1; };
  // pass 1: EMA9 continuous, session VWAP from 09:30; collect crosses (bar, dir) inside the window, with VWAP-slope and first/clean flags
  struct X { size_t i; int dir; bool first, clean; int vsl; };
  std::vector<X> xs; std::vector<double> e9v(s.size(), NAN);
  { double e9 = NAN; int curDay = -1; double pv = 0, vv = 0; int sign = 0, nday = 0; int64_t last = 0; std::vector<double> vwh;
    for (size_t i = 0; i < s.size(); ++i) { const double c = s.c[i]; e9 = std::isnan(e9) ? c : e9 + 2.0 / 10 * (c - e9); e9v[i] = e9;
      const int di = s.day_of[i]; if (di < 0) continue; const int tm = tday_min(s.t[i]);
      if (tm < T0 || tm >= TEND) continue;
      if (di != curDay) { curDay = di; pv = vv = 0; sign = 0; nday = 0; last = 0; vwh.clear(); }
      pv += (s.h[i] + s.l[i] + c) / 3 * s.v[i]; vv += s.v[i]; const double vw = vv > 0 ? pv / vv : c; vwh.push_back(vw);
      const int sg = e9 > vw ? 1 : e9 < vw ? -1 : 0;
      if (sg && sign && sg != sign && tm > T0) { const bool clean = last == 0 || s.t[i] - last > 15 * 60;
        const double dv = vwh.size() > 10 ? vw - vwh[vwh.size() - 11] : 0; const int vsl = dv > 0 ? 1 : dv < 0 ? -1 : 0;
        xs.push_back({i, sg, nday == 0, clean, vsl}); nday++; last = s.t[i]; }
      if (sg) sign = sg; } }
  std::vector<int> holdM(xs.size(), 100000);   // minutes to the next opposite cross the same day
  for (size_t k = 0; k + 1 < xs.size(); ++k) if (s.day_of[xs[k + 1].i] == s.day_of[xs[k].i]) holdM[k] = (int)((s.t[xs[k + 1].i] - s.t[xs[k].i]) / 60);
  static Acc acc[NSIDE][NX][NW][NF]; static int64_t busy[NSIDE][NX][NW][NF] = {};
  std::mt19937 rng(20261031); long nX = 0; std::set<int> days;
  for (size_t k = 0; k < xs.size(); ++k) { const X& x0 = xs[k]; const size_t i = x0.i; const int di = s.day_of[i]; const Day& d = s.days[di];
    if (!d.ok || d.rollwin || !(d.atr > 0)) continue; const int tm = tday_min(s.t[i]);
    nX++; days.insert(di); const double A = d.atr;
    const int gap = std::isnan(d.pc) || std::isnan(d.ro) ? 0 : d.ro > d.pc ? 1 : d.ro < d.pc ? -1 : 0;
    const int wslot = tm < 960 ? 1 : tm < 990 ? 2 : 3;
    for (int sd = 0; sd < NSIDE; ++sd) { const int td = sd == 0 ? x0.dir : -x0.dir;
      const bool slopeOk = x0.vsl != 0 && x0.vsl == td;   // VWAP moving the trade's way over the last 10 bars
      const bool gapOk = gap != 0 && gap == td;
      const bool f[NF] = {true, x0.first, x0.clean, slopeOk, gapOk, slopeOk && gapOk};
      for (int x = 0; x < NX; ++x) { int mins = 0; const double p = trade(i, td, x, std::max(holdM[k], 1), A, mins); if (std::isnan(p)) continue;
        const double net = p / A * Anow - cost; const int64_t exitT = s.t[i] + (int64_t)std::max(mins, 1) * 60;
        double tw = NAN;
        for (int w : {0, wslot}) for (int ff = 0; ff < NF; ++ff) { if (!f[ff] || s.t[i] < busy[sd][x][w][ff]) continue; busy[sd][x][w][ff] = exitT;
          if (std::isnan(tw)) { double sum = 0; int nt = 0; for (int z = 0; z < 10 && nt < 5; ++z) { const int od = good[rng() % good.size()]; if (od == di) continue;
              const long j = barAt(od, tm); if (j < 0) continue; const double A2 = s.days[od].atr; int m2;
              const double q = trade(j, td, x, std::max(holdM[k], 1), A2, m2); if (std::isnan(q)) continue; sum += q / A2 * Anow - cost; nt++; }
            tw = nt ? net - sum / nt : 0; }
          Acc& a = acc[sd][x][w][ff]; a.s += net; a.n++; a.w += net > 0; (net > 0 ? a.gw : a.gl) += std::fabs(net); a.raw += p;
          const int e = era(d.date / 10000); a.m[e] += net; a.c[e]++; a.tw += tw; a.ny++; } } } }
  const double yrs = days.empty() ? 1 : (double)good.size() / 252.0;
  printf("EMA9 (1m) crossing session VWAP, entries 09:31-11:00 ET, flat 11:00 — %s, %ld crosses on %zu days (%.1f/day). Cost %.1f pts RT. Points scaled to today's ATR (%.0f).\n",
         sym.c_str(), nX, days.size(), days.empty() ? 0.0 : (double)nX / days.size(), cost, Anow);
  printf("Cells: 2010-15 | 2016-20 | 2021-24 | 2025-26 mean net pts (n) · all: net pts/trade, raw gross pts/trade (unscaled), win %%, PF, trades/yr · twin = trade minus random other days · periods > 0.\n");
  printf("PASS = n>=150, all four periods > 0, twin > 0 (then the same cell on ES).\n");
  for (int sd = 0; sd < NSIDE; ++sd) for (int x = 0; x < NX; ++x) { printf("\n######## %s · %s\n", SIDEN[sd], XN[x]);
    for (int w = 0; w < NW; ++w) for (int ff = 0; ff < NF; ++ff) { const Acc& a = acc[sd][x][w][ff]; if (a.n < 50) continue; int pos = 0, have = 0;
      printf("  %-12s %-16s", WN[w], FN[ff]);
      for (int e = 0; e < 4; ++e) { if (a.c[e] < 20) printf("   —    (%5.0f) |", a.c[e]); else { printf(" %+6.2f (%5.0f) |", a.m[e] / a.c[e], a.c[e]); have++; pos += a.m[e] > 0; } }
      const bool pass = a.n >= 150 && have == 4 && pos == 4 && a.tw / a.ny > 0;
      printf(" all %+6.2f raw %+6.2f win %2.0f%% PF %.2f %4.0f/yr · twin %+6.2f · %d/%d%s\n", a.s / a.n, a.raw / a.n, 100 * a.w / a.n,
             a.gl > 0 ? a.gw / a.gl : 99.0, a.n / yrs, a.ny ? a.tw / a.ny : 0.0, pos, have, pass ? "  << PASS" : ""); } }
  return 0;
}
