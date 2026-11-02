// 2026-11-01 flag_pairday.cpp (founder: "find more high win rate trades. test all of these combos on flags maybe?").
// Flags combined with the one filter that holds — the 10:00 path × direction day — and with close targets. Fixed before the run:
//  PAIR DAY  at the 10:00 bar: path |px − 09:30 open| / (09:30-09:59 range) ≥ 0.55 AND (gap side: |open − prior RTH close| ≥ 0.1 ATR
//            with sign = sign(px − open), OR momentum side: efficiency of the last 45 one-minute moves ≥ 0.3 with that sign and px on
//            that side of VWAP). Pair direction = sign(px − open). Roll-window days skipped.
//  FLAGS     (flag_trades_export.cpp's detector) 1m: pole 10 bars ≥ 0.10 ATR, flag 5 bars ≤ 0.6 × pole · 3m: 3 ≥ 0.10, 2 ≤ 0.8 ·
//            5m: 4 ≥ 0.10, 3 ≤ 0.6; breakout = a completed bar closing beyond the flag; entry at that close; stop beyond the flag + 1
//            tick; target k R, k = 0.5 / 0.75 / 1 / 1.5; flat 15:55. Entries 10:01-14:30, ≤ 3 a day, one at a time per cell.
//  DAY SETS  W pair days, flag WITH the pair direction · A pair days, flag AGAINST it · N non-pair days, flag on the day's side
//            (px on the same side of the 09:30 open and VWAP) · D every day, flag on the day's side.
//  COST      3.5 pts per round trip (live) at the day's price; also shown at 1.5. Periods 2011-18 | 2019-24 | 2025-26.
//  PASS      n ≥ 150, net > 0 at 3.5 in all three periods. A W pass must also beat D at the same tf × target (the pair day adds).
// Usage: flag_pairday [NQ|ES]. Read-only on data/edge_lab/cache.
#include "research/meta.hpp"
#include <cstdio>
using namespace lab;
struct FB { double o, h, l, c; };
static double flagStop(const std::vector<FB>& b, int N, int F, double m, double tight, int D, double A) {
  int n = b.size(); if (n < N + F + 1 || !D) return NAN; int p0 = n - 1 - F - N, p1 = n - 2 - F;
  double pole = D * (b[p1].c - b[p0].o); if (pole < m * A) return NAN; double fh = -1e18, fl = 1e18;
  for (int k = n - 1 - F; k < n - 1; ++k) { fh = std::max(fh, b[k].h); fl = std::min(fl, b[k].l); }
  if (fh - fl > tight * pole) return NAN; double c = b[n - 1].c; if (D > 0 ? !(c > fh) : !(c < fl)) return NAN; return D > 0 ? fl - 0.25 : fh + 0.25; }
enum { NS = 4, NT = 3, NK = 4, NE = 3 };
static const char* SN[NS] = {"W pair day, with", "A pair day, against", "N non-pair day", "D every day"};
static const int TF[NT] = {1, 3, 5}, FN_[NT] = {10, 3, 4}, FF[NT] = {5, 2, 3};
static const double FM[NT] = {0.10, 0.10, 0.10}, FT[NT] = {0.6, 0.8, 0.6}, KR[NK] = {0.5, 0.75, 1.0, 1.5};
struct Acc { double n = 0, w = 0, s = 0, s15 = 0, gw = 0, gl = 0, R = 0, m[NE] = {0, 0, 0}, c[NE] = {0, 0, 0}; };
int main(int argc, char** argv) {
  const std::string sym = argc > 1 ? argv[1] : "NQ"; const double cost = sym == "ES" ? 1.0 : 3.5, cost2 = sym == "ES" ? 0.5 : 1.5;
  std::set<int> fomc; paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw("data/edge_lab/cache", sym, s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix);
  static Acc acc[NS][NT][NK]; long pairDays = 0, days = 0;
  for (auto& d : s.days) {
    if (!d.ok || d.rollwin || !(d.atr > 0) || d.rth0 < 0 || d.date < 20110101) continue; const double A = d.atr; ++days;
    const int e = d.date <= 20181231 ? 0 : d.date <= 20241231 ? 1 : 2;
    // the 10:00 bar
    long i10 = -1; for (int i = d.rth0; i < d.b1; ++i) if (tday_min(s.t[i]) >= hm_to_tday(10, 0)) { i10 = i; break; }
    if (i10 < 0 || i10 - d.rth0 < 25) continue;
    const double so = s.o[d.rth0], px = s.o[i10]; double hi = -1e18, lo = 1e18, pv = 0, vv = 0;
    for (long i = d.rth0; i < i10; ++i) { hi = std::max(hi, (double)s.h[i]); lo = std::min(lo, (double)s.l[i]); pv += (s.h[i] + s.l[i] + s.c[i]) / 3.0 * s.v[i]; vv += s.v[i]; }
    const double vw10 = vv > 0 ? pv / vv : px, eff = hi > lo ? std::fabs(px - so) / (hi - lo) : 0; const int pd = px > so ? 1 : px < so ? -1 : 0;
    bool gapSide = !std::isnan(d.pc) && std::fabs(so - d.pc) >= 0.1 * A && (so - d.pc) * pd > 0, momSide = false;
    if (i10 >= 46) { double path = 0; for (long k = i10 - 45; k < i10; ++k) path += std::fabs(s.c[k] - s.c[k - 1]);
      const double net = s.c[i10 - 1] - s.c[i10 - 46]; momSide = path > 0 && std::fabs(net) / path >= 0.3 && net * pd > 0 && (px - vw10) * pd > 0; }
    const bool pairDay = pd != 0 && eff >= 0.55 && (gapSide || momSide); pairDays += pairDay;
    // walk the session: build tf bars, detect flags, manage one position per cell
    struct Pos { int dir = 0; double e = 0, st = 0, tg = 0, R = 0; } pos[NS][NT][NK]; int nday[NS][NT][NK] = {};
    std::vector<FB> bars[NT]; FB cur[NT]; int curN[NT] = {0, 0, 0}; pv = vv = 0;
    for (int i = d.rth0; i < d.b1; ++i) { const int tm = tday_min(s.t[i]); if (tm >= hm_to_tday(16, 0)) break;
      pv += (s.h[i] + s.l[i] + s.c[i]) / 3.0 * s.v[i]; vv += s.v[i]; const double vw = vv > 0 ? pv / vv : s.c[i];
      // exits first (the bar's own range), stop before target
      for (int a = 0; a < NS; ++a) for (int t = 0; t < NT; ++t) for (int k = 0; k < NK; ++k) { Pos& p = pos[a][t][k]; if (!p.dir) continue;
        double out = NAN; const bool hs = p.dir > 0 ? s.l[i] <= p.st : s.h[i] >= p.st, ht = p.dir > 0 ? s.h[i] >= p.tg : s.l[i] <= p.tg;
        if (hs) out = p.st; else if (ht) out = p.tg; else if (tm >= hm_to_tday(15, 55)) out = s.o[i];
        if (std::isnan(out)) continue; const double g = p.dir * (out - p.e), net = g - cost; Acc& c = acc[a][t][k];
        c.n++; c.w += net > 0; c.s += net; c.s15 += g - cost2; (net > 0 ? c.gw : c.gl) += std::fabs(net); c.R += net / p.R; c.m[e] += net; c.c[e]++; p.dir = 0; }
      // tf bars: a bar completes at the close of minute i when (minutes since 09:30 + 1) % tf == 0
      const int since = (int)(tm - hm_to_tday(9, 30));
      for (int t = 0; t < NT; ++t) {
        if (curN[t] == 0) cur[t] = {s.o[i], s.h[i], s.l[i], s.c[i]}; else { cur[t].h = std::max(cur[t].h, (double)s.h[i]); cur[t].l = std::min(cur[t].l, (double)s.l[i]); cur[t].c = s.c[i]; }
        if (++curN[t] < TF[t] && (since + 1) % TF[t] != 0) continue;
        bars[t].push_back(cur[t]); curN[t] = 0;
        if (tm < hm_to_tday(10, 0) || tm > hm_to_tday(14, 30)) continue;
        for (int D : {1, -1}) { const double st = flagStop(bars[t], FN_[t], FF[t], FM[t], FT[t], D, A); if (std::isnan(st)) continue;
          const double en = bars[t].back().c, R = std::fabs(en - st); if (R < 1.0) continue;
          const bool daySide = D * (en - so) > 0 && D * (en - vw) > 0;
          bool in[NS] = {pairDay && D == pd, pairDay && D == -pd, !pairDay && daySide, daySide};
          for (int a = 0; a < NS; ++a) { if (!in[a]) continue;
            for (int k = 0; k < NK; ++k) { Pos& p = pos[a][t][k]; if (p.dir || nday[a][t][k] >= 3) continue;
              p = {D, en, st, en + D * KR[k] * R, R}; ++nday[a][t][k]; } } } }
    }
  }
  const char* EN[NE] = {"2011-18", "2019-24", "2025-26"};
  printf("Flags × the 10:00 pair day — %s, %ld sessions 2011-26, %ld pair days (%.0f %%). Net at the day's price, cost %.1f (also %.1f).\n", sym.c_str(), days, pairDays, 100.0 * pairDays / days, cost, cost2);
  printf("cells: n · win %% · net pts/trade (cost %.1f) · R/trade · PF · net @%.1f · periods 2011-18 | 2019-24 | 2025-26 net/trade (n) · PASS = n≥150 and all three > 0\n", cost, cost2);
  for (int a = 0; a < NS; ++a) { printf("\n## %s\n", SN[a]);
    for (int t = 0; t < NT; ++t) for (int k = 0; k < NK; ++k) { const Acc& c = acc[a][t][k]; if (c.n < 30) continue; int pos = 0;
      printf("  %dm %.2fR  n %5.0f  win %3.0f%%  %+6.2f pts  %+6.3f R  PF %.2f  @%.1f %+6.2f |", TF[t], KR[k], c.n, 100 * c.w / c.n, c.s / c.n, c.R / c.n, c.gl > 0 ? c.gw / c.gl : 99.0, cost2, c.s15 / c.n);
      for (int e2 = 0; e2 < NE; ++e2) { printf(" %+6.2f (%4.0f)", c.c[e2] ? c.m[e2] / c.c[e2] : 0, c.c[e2]); pos += c.c[e2] > 0 && c.m[e2] > 0; }
      printf("%s\n", c.n >= 150 && pos == NE ? "  << PASS" : ""); } }
  return 0;
}
