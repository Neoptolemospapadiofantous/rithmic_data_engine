// 2026-10-30 midday.cpp (founder: "find entries from 12:00 until 15:00 for mean reverse then follow the trend"). Afternoon pullback
// entries: price reverts toward VWAP / a band / EMA 9 AGAINST the morning trend, then turns back WITH it. Same output format as
// ny_e2e.cpp so ny_e2e.py runs the walk-forward selection, daily rules and prop simulation on it. Fixed before the run:
//  WINDOW  entries 12:00-15:00 ET, slots 12:00-12:59 · 13:00-13:59 · 14:00-15:00; flat 15:55. NY VWAP from 09:30.
//  TREND   (direction allowed, at the signal bar)
//          GP path: |close − 09:30 open| / (09:30 → now range) ≥ 0.5, direction = side of the move
//          GS side: share of 1m closes above VWAP since 09:30 ≥ 0.75 → up, ≤ 0.25 → down
//          GV VWAP slope over the last 60 min beyond ±0.2 SD
//          GA GP and GS agree
//          GN control: no trend rule, direction = the side of VWAP price is on
//  ENTRY   (each needs the pullback first)
//          PW wick: bar pokes through VWAP / the ±1 SD band on the trend side and closes back, wick ≥ half the bar → enter at close
//          PB the same wick, stop entry 1 tick past the wick bar within 3 bars
//          PE EMA pullback: a close on the wrong side of EMA 9 in the last 15 bars, now EMA 7 crosses back over EMA 9 with the trend,
//             price on the trend side of VWAP
//          PR retracement: price has given back ≥ 38 % of the move from the 09:30 open to the day's extreme in the trend direction,
//             now a 1m close back across EMA 9 with the trend
//  STOP    PW / PB: the level ∓ 0.5 SD · PE / PR: the pullback's extreme (last 15 bars) ∓ 1 tick. Min 2 pts.
//  EXIT    X0 hold to 15:55 · X1 2R · R2 trail 1R once 1R up · P1RB / P15B two contracts, one off at 1R / +15 pts (today's ATR),
//          runner to 15:55 with its stop at break-even once the first is off (pts per contract).
//  CELLS   entry × trend × slot × exit, one position per cell. Feature columns are written as 0 (not used here).
// Usage: midday [NQ|ES] > out.csv
#include "research/meta.hpp"
#include <cstdio>
#include <fstream>
using namespace lab;
enum { NEn = 4, NG = 5, NB = 3, NX = 5 };
static const char* EN[NEn] = {"PW", "PB", "PE", "PR"};
static const char* GN[NG] = {"GP", "GS", "GV", "GA", "GN"};
static const char* BN[NB] = {"1200", "1300", "1400"};
static const char* XN[NX] = {"X0", "X1", "R2", "P1RB", "P15B"};
int main(int argc, char** argv) {
  const std::string sym = argc > 1 ? argv[1] : "NQ"; const double tick = 0.25;
  std::set<int> fomc; { std::ifstream f("data/edge_lab/cache/fomc.txt"); std::string l; while (std::getline(f, l)) { int y, mo, d; if (sscanf(l.c_str(), "%d-%d-%d", &y, &mo, &d) == 3) fomc.insert(y * 10000 + mo * 100 + d); } }
  paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw("data/edge_lab/cache", sym, s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix);
  std::vector<float> E7(s.size()), E9(s.size());
  for (size_t i = 0; i < s.size(); ++i) { const bool rs = i == 0 || s.t[i] - s.t[i - 1] > 1800;
    E7[i] = rs ? s.c[i] : E7[i - 1] + (s.c[i] - E7[i - 1]) * (2.0 / 8); E9[i] = rs ? s.c[i] : E9[i - 1] + (s.c[i] - E9[i - 1]) * (2.0 / 10); }
  std::vector<float> VW(s.size(), NAN), SD(s.size(), NAN), SH(s.size(), NAN), HI(s.size(), NAN), LO(s.size(), NAN); std::vector<int> since(s.size(), -1);
  { double pv = 0, pq = 0, vv = 0, na = 0, nb = 0, hi = 0, lo = 0; int64_t t0 = 0; bool on = false; int prevD = -2;
    for (size_t i = 0; i < s.size(); ++i) { const int di = s.day_of[i]; if (di < 0) { on = false; continue; } const int tm = tday_min(s.t[i]);
      if (tm < 930 || tm >= 1320) { on = false; continue; }
      if (!on || di != prevD) { pv = pq = vv = na = nb = 0; hi = -1e18; lo = 1e18; t0 = s.t[i]; on = true; prevD = di; }
      const double p = (s.h[i] + s.l[i] + s.c[i]) / 3.0, v = std::max(1.0f, s.v[i]); pv += p * v; pq += p * p * v; vv += v;
      VW[i] = (float)(pv / vv); SD[i] = (float)std::sqrt(std::max(0.0, pq / vv - (pv / vv) * (pv / vv))); since[i] = (int)((s.t[i] - t0) / 60);
      nb++; na += s.c[i] > VW[i]; SH[i] = (float)(na / nb); hi = std::max(hi, (double)s.h[i]); lo = std::min(lo, (double)s.l[i]); HI[i] = (float)hi; LO[i] = (float)lo; } }
  size_t xj = 0; double xp = 0;
  auto sim = [&](size_t j0, double e, int dir, double stD, int x, double sc) -> double {
    const int di = s.day_of[j0 - 1]; double stP = e - dir * stD, best = e, ra = NAN;
    const bool two = x >= 3; const double tgA = x == 3 ? stD : 15 * sc, tg2 = e + dir * 2 * stD;
    for (size_t j = j0; j < s.size() && s.day_of[j] == di; ++j) { xj = j;
      if (tday_min(s.t[j]) >= 1315 || dir * (s.o[j] - stP) <= 0) { xp = s.o[j]; const double rb = dir * (s.o[j] - e); return two && !std::isnan(ra) ? (ra + rb) / 2 : rb; }
      if (dir > 0 ? s.l[j] <= stP : s.h[j] >= stP) { xp = stP; const double rb = dir * (stP - e); return two && !std::isnan(ra) ? (ra + rb) / 2 : rb; }
      if (x == 1 && (dir > 0 ? s.h[j] >= tg2 : s.l[j] <= tg2)) { xp = tg2; return 2 * stD; }
      if (two && std::isnan(ra) && (dir > 0 ? s.h[j] >= e + dir * tgA : s.l[j] <= e + dir * tgA)) { ra = tgA; stP = e; }
      best = dir > 0 ? std::max(best, (double)s.h[j]) : std::min(best, (double)s.l[j]);
      if (x == 2 && dir * (best - e) >= stD && dir * (best - dir * stD - stP) > 0) stP = best - dir * stD; }
    return NAN; };
  static int64_t busy[NEn][NG][NB][NX];
  printf("entry,gate,slot,exit,date,te,dir,E,tx,xp,pts,atr,dlt,d5,bk,poc,va,vix,news\n");
  for (size_t i = 61; i + 4 < s.size(); ++i) {
    const int di = s.day_of[i]; if (di < 0 || s.day_of[i + 1] != di) continue; const Day& d = s.days[di];
    if (!d.ok || d.rollwin || !(d.atr > 0) || d.date > 20261023) continue;
    const int tm = tday_min(s.t[i]); if (tm < 1080 || tm > 1260) continue;   // 12:00 → 15:00
    if (since[i] < 60 || !(SD[i] > 0) || std::isnan(VW[i]) || s.day_of[i - 60] != di) continue;
    const int bk = tm < 1140 ? 0 : tm < 1200 ? 1 : 2;
    const double rng = std::max(1.0, (double)(HI[i] - LO[i])), mv = s.c[i] - d.ro, path = std::fabs(mv) / rng;
    const int gp = path >= 0.5 ? (mv > 0 ? 1 : -1) : 0, gs = SH[i] >= 0.75 ? 1 : SH[i] <= 0.25 ? -1 : 0;
    const double sl = (VW[i] - VW[i - 60]) / SD[i]; const int gv = sl > 0.2 ? 1 : sl < -0.2 ? -1 : 0;
    const int gn = s.c[i] > VW[i] ? 1 : -1;
    const int gd[NG] = {gp, gs, gv, gp != 0 && gp == gs ? gp : 0, gn};
    const double sc = d.atr / 307.0, rg = s.h[i] - s.l[i];
    for (int dir : {1, -1}) {
      bool any = false; for (int g = 0; g < NG; ++g) any |= gd[g] == dir; if (!any) continue;
      struct Sig { int en; size_t j0; double E, stD; }; std::vector<Sig> sigs;
      for (int lv = 0; lv <= 1; ++lv) { const double L = VW[i] + dir * lv * SD[i];
        const bool wick = rg > 0 && (dir > 0 ? (s.l[i] <= L && s.c[i] > L && std::min(s.o[i], s.c[i]) - s.l[i] >= 0.5 * rg)
                                             : (s.h[i] >= L && s.c[i] < L && s.h[i] - std::max(s.o[i], s.c[i]) >= 0.5 * rg));
        if (!wick) continue;
        sigs.push_back({0, i + 1, s.c[i], std::max(2.0, dir * (s.c[i] - (L - dir * 0.5 * SD[i])))});
        const double trig = dir > 0 ? s.h[i] + tick : s.l[i] - tick, ext = dir > 0 ? s.l[i] : s.h[i];
        for (size_t j = i + 1; j <= i + 3 && s.day_of[j] == di; ++j) {
          if (dir > 0 ? s.l[j] <= ext - tick : s.h[j] >= ext + tick) break;
          if (dir > 0 ? s.h[j] >= trig : s.l[j] <= trig) { const double E = dir > 0 ? std::max((double)s.o[j], trig) : std::min((double)s.o[j], trig);
            if (j + 1 < s.size() && s.day_of[j + 1] == di) sigs.push_back({1, j + 1, E, std::max(2.0, dir * (E - (L - dir * 0.5 * SD[i])))}); break; } }
        break; }
      double pext = s.c[i]; bool pulled = false;
      for (size_t j = i - 15; j < i; ++j) { if (dir * (s.c[j] - E9[j]) < 0) pulled = true; pext = dir > 0 ? std::min(pext, (double)s.l[j]) : std::max(pext, (double)s.h[j]); }
      pext = dir > 0 ? std::min(pext, (double)s.l[i]) : std::max(pext, (double)s.h[i]);
      const double pstop = std::max(2.0, dir * (s.c[i] - pext) + tick);
      if (pulled && dir * (E7[i] - E9[i]) > 0 && dir * (E7[i - 1] - E9[i - 1]) <= 0 && dir * (s.c[i] - VW[i]) > 0) sigs.push_back({2, i + 1, s.c[i], pstop});
      { const double ext = dir > 0 ? HI[i - 1] : LO[i - 1], move = dir * (ext - d.ro);
        if (move > 0 && dir * (ext - pext) >= 0.38 * move && dir * (s.c[i] - E9[i]) > 0 && dir * (s.c[i - 1] - E9[i - 1]) <= 0) sigs.push_back({3, i + 1, s.c[i], pstop}); }
      for (const Sig& g : sigs) for (int gt = 0; gt < NG; ++gt) { if (gd[gt] != dir) continue;
        for (int x = 0; x < NX; ++x) { int64_t& b = busy[g.en][gt][bk][x]; if (s.t[g.j0 - 1] < b) continue;
          const double r = sim(g.j0, g.E, dir, g.stD, x, sc); if (std::isnan(r)) continue; b = s.t[xj];
          printf("%s,%s,%s,%s,%d,%lld,%d,%.2f,%lld,%.2f,%.2f,%.1f,0,0,0,0,0,%.2f,0\n", EN[g.en], GN[gt], BN[bk], XN[x], d.date, (long long)s.t[g.j0 - 1], dir, g.E,
                 (long long)s.t[xj], xp, r, d.atr, std::isnan(d.vix) ? -1.0 : d.vix); } } } }
  return 0;
}
