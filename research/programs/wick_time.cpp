// 2026-10-30 wick_time.cpp (founder: "what about times of the day. trend should only happen after 10 I guess. anything else is mean
// reversing at that point"). wick_path.cpp with: VWAP armed 5 min after 09:30 (not 30) so 09:35-10:00 can trade; a MEAN-REVERSION
// setup added (BUY wick at −1 / −2 SD, SELL wick at +1 / +2 SD, exit X0 target VWAP live · X1 2R, gate M0 none · M1 VWAP slope flat
// |slope| ≤ 0.2 SD); the slope lookback is min(30 min, time since 09:30); results by ENTRY TIME bucket 09:35-10:00 · 10-11 · 11-12 ·
// 12-13 · 13-15:40. Trend gates kept: Q0 slope, Q2 path+gap+slope (≥ 10:01 by construction). Flow dimension dropped (O0 only).
// NEWS (founder: "unless its news"): every cell split by day type — N0 normal day · N1 news day (FOMC decision, NFP, CPI, PPI, or a
// big-tech earnings reaction session). The idea, written before the run: trend pays after 10:00, mean reversion before, except on news
// days where the trend can start at the open.
// wick_path.cpp header follows.
// (was: founder: "we also have some other data for this no?" → "test these"). wick_regime.cpp's NY trend setup
// (a wick through VWAP / the ±1 SD band on the trend side, closing back) with the day's trend read from other data. Fixed before the run:
//  SETUP   NY only (VWAP from 09:30, armed 30 min after). BUY wick = low ≤ L, close > L, lower wick ≥ half the range, L = VWAP or +1 SD;
//          SELL mirrored at VWAP / −1 SD. W1 enter at the wick bar's close · W2 stop entry 1 tick past the wick bar within 3 bars.
//          Stop S1 wick extreme ∓ 1 tick (min 2 pts) · S2 level ∓ 0.5 SD. Exit X0 hold to 15:55 · X1 fixed 2R. One position per cell.
//  TREND   (the direction a wick may be traded; known at the wick bar)
//          Q0 VWAP slope over 30 min > ±0.2 SD (wick_regime's rule, baseline)
//          Q1 path + gap: at the 10:00 bar's close, path = |close − 09:30 open| / max(09:30-10:00 range, 1) ≥ 0.55 and the move is on
//             the gap side (gap = 09:30 open − prior RTH close, ≥ 0.1 ATR) → trend = gap side for the rest of the day (entries ≥ 10:01)
//          Q2 Q1 and Q0 agree at the wick bar
//          Q3 path only: path ≥ 0.55 at 10:00, trend = the side of the move (no gap needed)
//  FLOW    (aggressor volume, days with MBO / collector data only — NQ 2023-03 → 2026-03 + 2026-09 →)
//          O0 all days · O1 flow days, no flow rule (the like-for-like base) · O2 flow days, cumulative delta (buy − sell) since 09:30
//          agrees with the trade · O3 flow days, delta disagrees.
//  VIX     size rule only: every cell also reports net per trade by the prior close's VIX (< 15, 15-20, ≥ 20).
//  CONTROL "off" = the same wick on days the trend gate is not met (direction from the side of VWAP). Twin = 5 random other days.
//  COST    NQ 1.5 / ES 0.5 pts, points scaled to today's ATR.
//  PASS    O0: n ≥ 150, net > 0 in all 4 eras, beats twin and off, ES same cell net > 0. O2: n ≥ 100, net > 0 in 2023-24 and 2025-26,
//          beats twin and beats O1 (same days without the flow rule).
// Usage: wick_path [NQ|ES]. TRADES=<file> CELL=lvl,wick,trend,flow,stop,exit dumps one "on" cell.
#include "research/meta.hpp"
#include <cstdio>
#include <fstream>
#include <random>
using namespace lab;
enum { NU = 2, NL = 2, NWK = 2, NG = 2, NS = 2, NX = 2, NB = 5, NN = 2 };
static const char* UN[NU] = {"MR fade band", "TR trend side"};
static const char* LNm[NU][NL] = {{"1SD", "2SD"}, {"VWAP", "1SD"}};
static const char* KN[NWK] = {"W1 close", "W2 break"};
static const char* GN[NU][NG] = {{"M0 none", "M1 slope flat"}, {"Q0 slope", "Q2 path+gap+slope"}};
static const char* SN[NS] = {"S1 wick", "S2 0.5SD"};
static const char* XN[NU][NX] = {{"X0 VWAP", "X1 2R"}, {"X0 hold 15:55", "X1 2R"}};
static const char* BN[NB] = {"09:35-10:00", "10-11", "11-12", "12-13", "13-15:40"};
static const char* NNm[NN] = {"normal day", "news day"};
struct Acc { double s = 0, n = 0, w = 0, gw = 0, gl = 0, tw = 0, ny = 0, m[4] = {0, 0, 0, 0}, c[4] = {0, 0, 0, 0}; };
int main(int argc, char** argv) {
  const std::string sym = argc > 1 ? argv[1] : "NQ"; const double cost = sym == "ES" ? 0.5 : 1.5, tick = 0.25;
  std::set<int> fomc; { std::ifstream f("data/edge_lab/cache/fomc.txt"); std::string l; while (std::getline(f, l)) { int y, mo, d; if (sscanf(l.c_str(), "%d-%d-%d", &y, &mo, &d) == 3) fomc.insert(y * 10000 + mo * 100 + d); } }
  paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw("data/edge_lab/cache", sym, s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix); load_events("data/edge_lab/cache", s);
  std::vector<int> good; for (size_t di = 0; di < s.days.size(); ++di) { const Day& d = s.days[di]; if (d.ok && !d.rollwin && d.atr > 0) good.push_back((int)di); }
  const double Anow = s.days[good.back()].atr;
  auto era = [](int y) { return y <= 2015 ? 0 : y <= 2020 ? 1 : y <= 2024 ? 2 : 3; };
  std::vector<float> VW(s.size(), NAN), SD(s.size(), NAN); std::vector<int> since(s.size(), -1);
  { double pv = 0, pq = 0, vv = 0; int64_t t0 = 0; bool on = false; int prevD = -2;
    for (size_t i = 0; i < s.size(); ++i) { const int di = s.day_of[i]; if (di < 0) { on = false; continue; } const int tm = tday_min(s.t[i]);
      if (tm < 930 || tm >= 1320) { on = false; continue; }
      if (!on || di != prevD) { pv = pq = vv = 0; t0 = s.t[i]; on = true; prevD = di; }
      const double p = (s.h[i] + s.l[i] + s.c[i]) / 3.0, v = std::max(1.0f, s.v[i]); pv += p * v; pq += p * p * v; vv += v;
      VW[i] = (float)(pv / vv); SD[i] = (float)std::sqrt(std::max(0.0, pq / vv - (pv / vv) * (pv / vv))); since[i] = (int)((s.t[i] - t0) / 60); } }
  std::vector<int> pgap(s.days.size(), 0);
  for (size_t di = 0; di < s.days.size(); ++di) { const Day& d = s.days[di]; if (!d.ok || d.rth0 < 0) continue;
    double hi = -1e18, lo = 1e18; long b10 = -1;
    for (int i = d.rth0; i < d.b1 && tday_min(s.t[i]) <= 960; ++i) { hi = std::max(hi, (double)s.h[i]); lo = std::min(lo, (double)s.l[i]); if (tday_min(s.t[i]) == 960) b10 = i; }
    if (b10 < 0) continue; const double mv = s.c[b10] - d.ro, path = std::fabs(mv) / std::max(hi - lo, 1.0); if (path < 0.55) continue;
    const int md = mv > 0 ? 1 : -1;
    if (!d.rollwin && !std::isnan(d.pc) && d.atr > 0) { const double g = (d.ro - d.pc) / d.atr; if (std::fabs(g) >= 0.1 && (g > 0 ? 1 : -1) == md) pgap[di] = md; } }
  size_t xj = 0; double xp = 0;
  // tk 0 = VWAP live target; fx > 0 fixed target
  auto sim = [&](size_t j0, double e, int dir, double stD, int tk, double fx) -> double {
    const int di = s.day_of[j0 - 1]; const double stP = e - dir * stD;
    for (size_t j = j0; j < s.size() && s.day_of[j] == di; ++j) { xj = j;
      if (tday_min(s.t[j]) >= 1315 || dir * (s.o[j] - stP) <= 0) { xp = s.o[j]; return dir * (s.o[j] - e); }
      if (dir > 0 ? s.l[j] <= stP : s.h[j] >= stP) { xp = stP; return dir * (stP - e); }
      double tgP = NAN; if (fx > 0) tgP = e + dir * fx; else if (tk == 0 && !std::isnan(VW[j - 1])) { tgP = VW[j - 1]; if (dir * (tgP - e) <= 0) { xp = s.o[j]; return dir * (s.o[j] - e); } }
      if (!std::isnan(tgP) && (dir > 0 ? s.h[j] >= tgP : s.l[j] <= tgP)) { xp = tgP; return dir * (tgP - e); } }
    return NAN; };
  auto barAt = [&](int di, int tm) -> long { const Day& d = s.days[di]; for (int i = d.b0; i < d.b1; ++i) if (tday_min(s.t[i]) >= tm) return tday_min(s.t[i]) <= tm + 2 ? i : -1; return -1; };
  static Acc acc[NU][NL][NWK][NG][NS][NX][NB][NN]; static int64_t busy[NU][NL][NWK][NG][NS][NX][NB][NN];
  std::mt19937 rng(20261030); long nSig = 0; int nNews = 0; for (int di : good) { const Day& d = s.days[di]; nNews += d.fomc || d.nfp || d.cpi || d.ppi || d.earn; }
  for (size_t i = 31; i + 4 < s.size(); ++i) {
    const int di = s.day_of[i]; if (di < 0 || s.day_of[i + 1] != di) continue; const Day& d = s.days[di];
    if (!d.ok || d.rollwin || !(d.atr > 0) || d.date > 20261023) continue;
    const int tm = tday_min(s.t[i]); if (tm < 935 || tm >= 1300) continue;
    if (since[i] < 5 || !(SD[i] > 0) || std::isnan(VW[i])) continue;
    const double rg = s.h[i] - s.l[i]; if (rg <= 0) continue;
    const int bk = tm < 960 ? 0 : tm < 1020 ? 1 : tm < 1080 ? 2 : tm < 1140 ? 3 : 4;
    const int nw = (d.fomc || d.nfp || d.cpi || d.ppi || d.earn) ? 1 : 0;
    const int lb = std::min(30, since[i]); const size_t ib = i - lb;
    const double slope = (s.day_of[ib] == di && since[ib] >= 0) ? (VW[i] - VW[ib]) / SD[i] : 0;
    const int sdir = slope > 0.2 ? 1 : slope < -0.2 ? -1 : 0; const int pg = tm > 960 ? pgap[di] : 0;
    const double A = d.atr;
    for (int lv = -2; lv <= 2; ++lv) { const double L = VW[i] + lv * SD[i];
      for (int q = 0; q < 2; ++q) { const int dir = q == 0 ? 1 : -1;
        int u = -1, li = -1; if (dir * lv <= -1) { u = 0; li = std::abs(lv) - 1; } else if (dir * lv <= 1) { u = 1; li = std::abs(lv); }
        if (u < 0) continue;
        const bool wick = dir > 0 ? (s.l[i] <= L && s.c[i] > L && std::min(s.o[i], s.c[i]) - s.l[i] >= 0.5 * rg)
                                  : (s.h[i] >= L && s.c[i] < L && s.h[i] - std::max(s.o[i], s.c[i]) >= 0.5 * rg);
        if (!wick) continue; nSig++;
        const bool gate[NG] = {u == 0 ? true : sdir == dir, u == 0 ? sdir == 0 : (pg == dir && sdir == dir)};
        const double ext = dir > 0 ? s.l[i] : s.h[i];
        for (int k = 0; k < NWK; ++k) {
          size_t j0 = i + 1; double E = s.c[i];
          if (k == 1) { const double trig = dir > 0 ? s.h[i] + tick : s.l[i] - tick; bool hit = false;
            for (size_t j = i + 1; j <= i + 3 && s.day_of[j] == di; ++j) {
              if (dir > 0 ? s.l[j] <= ext - tick : s.h[j] >= ext + tick) break;
              if (dir > 0 ? s.h[j] >= trig : s.l[j] <= trig) { E = dir > 0 ? std::max((double)s.o[j], trig) : std::min((double)s.o[j], trig); j0 = j + 1; hit = true; break; } }
            if (!hit || j0 >= s.size() || s.day_of[j0] != di) continue; }
          const double st[NS] = {std::max(2.0, dir * (E - ext) + tick), std::max(2.0, dir * (E - (L - dir * 0.5 * SD[i])))};
          for (int g = 0; g < NG; ++g) { if (!gate[g]) continue;
            for (int si = 0; si < NS; ++si) for (int x = 0; x < NX; ++x) {
              int64_t& b = busy[u][li][k][g][si][x][bk][nw]; if (s.t[i] < b) continue;
              const double fx = x == 1 ? 2 * st[si] : 0; const int tk = (u == 0 && x == 0) ? 0 : 1;
              const double r = sim(j0, E, dir, st[si], tk, fx); if (std::isnan(r)) continue; b = s.t[xj];
              const double tgD = x == 1 ? fx : tk == 0 ? std::max(0.0, dir * (VW[i] - E)) : 0;
              double tw = 0; int nt = 0;
              for (int z = 0; z < 10 && nt < 5; ++z) { const int od = good[rng() % good.size()]; if (od == di) continue; const long j = barAt(od, tm); if (j < 0 || j + 1 >= (long)s.size()) continue;
                const double A2 = s.days[od].atr; const double uu = sim(j + 1, s.c[j], dir, std::max(st[si] / A * A2, 1.0), 1, tgD > 0 ? std::max(tgD / A * A2, 0.5) : 0);
                if (std::isnan(uu)) continue; nt++; tw += uu / A2 * Anow - cost; }
              const double net = r / A * Anow - cost; Acc& a = acc[u][li][k][g][si][x][bk][nw];
              a.s += net; a.n++; a.w += net > 0; (net > 0 ? a.gw : a.gl) += std::fabs(net);
              const int er = era(d.date / 10000); a.m[er] += net; a.c[er]++; if (nt) { a.tw += net - tw / nt; a.ny++; } } } } } } }
  printf("Wick off VWAP levels by time of day and news — %s 1m NY, 2010-07 → 2026-10-23. Cost %.2f. ATR %.0f. wicks %ld, news days %d\n", sym.c_str(), cost, Anow, nSig, nNews);
  printf("CSV: setup,level,wick,gate,stop,exit,time,day,n,net,win,pf,e1015,e1620,e2124,e2526,twin,pass\n");
  for (int u = 0; u < NU; ++u) for (int li = 0; li < NL; ++li) for (int k = 0; k < NWK; ++k) for (int g = 0; g < NG; ++g) for (int si = 0; si < NS; ++si)
  for (int x = 0; x < NX; ++x) for (int bk = 0; bk < NB; ++bk) for (int nw = 0; nw < NN; ++nw) {
    const Acc& a = acc[u][li][k][g][si][x][bk][nw]; if (a.n < 1) continue;
    bool pass = a.n >= (nw ? 60 : 150) && a.s > 0 && a.ny > 0 && a.tw > 0;
    printf("%s,%s,%s,%s,%s,%s,%s,%s,%.0f,%.3f,%.1f,%.2f", UN[u], LNm[u][li], KN[k], GN[u][g], SN[si], XN[u][x], BN[bk], NNm[nw], a.n, a.s / a.n, 100 * a.w / a.n, a.gl > 0 ? a.gw / a.gl : 99.0);
    for (int z = 0; z < 4; ++z) { const bool ok = a.c[z] >= 10; if (!ok || a.m[z] <= 0) pass = false; printf(",%s", ok ? std::to_string(a.m[z] / a.c[z]).c_str() : ""); }
    printf(",%.3f,%s\n", a.ny ? a.tw / a.ny : NAN, pass ? "PASS" : ""); }
  return 0;
}
