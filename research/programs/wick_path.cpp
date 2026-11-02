// 2026-10-30 wick_path.cpp (founder: "we also have some other data for this no?" → "test these"). wick_regime.cpp's NY trend setup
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
#include <random>
using namespace lab;
enum { NL = 2, NWK = 2, NQ = 4, NO = 4, NS = 2, NX = 2, NON = 2 };
static const char* LNm[NL] = {"VWAP", "1SD"};
static const char* KN[NWK] = {"W1 close", "W2 break"};
static const char* QN[NQ] = {"Q0 slope", "Q1 path+gap", "Q2 path+gap+slope", "Q3 path only"};
static const char* ON[NO] = {"O0 all days", "O1 flow days", "O2 delta agrees", "O3 delta against"};
static const char* SN[NS] = {"S1 wick", "S2 0.5SD"};
static const char* XN[NX] = {"X0 hold 15:55", "X1 2R"};
struct Acc { double s = 0, n = 0, w = 0, gw = 0, gl = 0, tw = 0, ny = 0, m[5] = {0, 0, 0, 0, 0}, c[5] = {0, 0, 0, 0, 0}, vs[3] = {0, 0, 0}, vc[3] = {0, 0, 0}; };
int main(int argc, char** argv) {
  const std::string sym = argc > 1 ? argv[1] : "NQ"; const double cost = sym == "ES" ? 0.5 : 1.5, tick = 0.25;
  std::set<int> fomc; paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw("data/edge_lab/cache", sym, s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix);
  std::vector<int> good; for (size_t di = 0; di < s.days.size(); ++di) { const Day& d = s.days[di]; if (d.ok && !d.rollwin && d.atr > 0) good.push_back((int)di); }
  const double Anow = s.days[good.back()].atr;
  auto era = [](int y) { return y <= 2015 ? 0 : y <= 2020 ? 1 : y <= 2022 ? 2 : y <= 2024 ? 3 : 4; };   // 2021-24 split 21-22 / 23-24 for flow
  std::vector<float> VW(s.size(), NAN), SD(s.size(), NAN), DL(s.size(), NAN); std::vector<int> since(s.size(), -1);
  { double pv = 0, pq = 0, vv = 0, dl = 0; int64_t t0 = 0; bool on = false; int prevD = -2;
    for (size_t i = 0; i < s.size(); ++i) { const int di = s.day_of[i]; if (di < 0) { on = false; continue; } const int tm = tday_min(s.t[i]);
      if (tm < 930 || tm >= 1320) { on = false; continue; }
      if (!on || di != prevD) { pv = pq = vv = dl = 0; t0 = s.t[i]; on = true; prevD = di; }
      const double p = (s.h[i] + s.l[i] + s.c[i]) / 3.0, v = std::max(1.0f, s.v[i]); pv += p * v; pq += p * p * v; vv += v; dl += 2.0 * s.bv[i] - s.v[i];
      VW[i] = (float)(pv / vv); SD[i] = (float)std::sqrt(std::max(0.0, pq / vv - (pv / vv) * (pv / vv))); since[i] = (int)((s.t[i] - t0) / 60); DL[i] = (float)dl; } }
  // per-day 10:00 path read
  std::vector<int> pgap(s.days.size(), 0), ponly(s.days.size(), 0);
  for (size_t di = 0; di < s.days.size(); ++di) { const Day& d = s.days[di]; if (!d.ok || d.rth0 < 0) continue;
    double hi = -1e18, lo = 1e18; long b10 = -1;
    for (int i = d.rth0; i < d.b1 && tday_min(s.t[i]) <= 960; ++i) { hi = std::max(hi, (double)s.h[i]); lo = std::min(lo, (double)s.l[i]); if (tday_min(s.t[i]) == 960) b10 = i; }
    if (b10 < 0) continue; const double mv = s.c[b10] - d.ro, path = std::fabs(mv) / std::max(hi - lo, 1.0); if (path < 0.55) continue;
    const int md = mv > 0 ? 1 : -1; ponly[di] = md;
    if (!d.rollwin && !std::isnan(d.pc) && d.atr > 0) { const double g = (d.ro - d.pc) / d.atr; if (std::fabs(g) >= 0.1 && (g > 0 ? 1 : -1) == md) pgap[di] = md; } }
  size_t xj = 0; double xp = 0;
  auto sim = [&](size_t j0, double e, int dir, double stD, double fx) -> double {
    const int di = s.day_of[j0 - 1]; const double stP = e - dir * stD;
    for (size_t j = j0; j < s.size() && s.day_of[j] == di; ++j) { xj = j;
      if (tday_min(s.t[j]) >= 1315 || dir * (s.o[j] - stP) <= 0) { xp = s.o[j]; return dir * (s.o[j] - e); }
      if (dir > 0 ? s.l[j] <= stP : s.h[j] >= stP) { xp = stP; return dir * (stP - e); }
      if (fx > 0 && (dir > 0 ? s.h[j] >= e + fx : s.l[j] <= e - fx)) { xp = e + dir * fx; return fx; } }
    return NAN; };
  auto barAt = [&](int di, int tm) -> long { const Day& d = s.days[di]; for (int i = d.b0; i < d.b1; ++i) if (tday_min(s.t[i]) >= tm) return tday_min(s.t[i]) <= tm + 2 ? i : -1; return -1; };
  FILE* tradesf = getenv("TRADES") ? fopen(getenv("TRADES"), "w") : nullptr; int dc[6] = {0, 1, 1, 0, 1, 0};
  if (getenv("CELL")) sscanf(getenv("CELL"), "%d,%d,%d,%d,%d,%d", &dc[0], &dc[1], &dc[2], &dc[3], &dc[4], &dc[5]);
  static Acc acc[NL][NWK][NQ][NO][NS][NX][NON]; static int64_t busy[NL][NWK][NQ][NO][NS][NX][NON];
  std::mt19937 rng(20261030); long nSig = 0;
  for (size_t i = 31; i + 4 < s.size(); ++i) {
    const int di = s.day_of[i]; if (di < 0 || s.day_of[i + 1] != di) continue; const Day& d = s.days[di];
    if (!d.ok || d.rollwin || !(d.atr > 0) || d.date > 20261023) continue;
    const int tm = tday_min(s.t[i]); if (tm < 930 || tm >= 1300) continue;
    if (since[i] < 30 || !(SD[i] > 0) || std::isnan(VW[i])) continue;
    const double rg = s.h[i] - s.l[i]; if (rg <= 0) continue;
    const bool slopeOk = s.day_of[i - 30] == di && since[i - 30] >= 0 && since[i - 30] < since[i];
    const double slope = slopeOk ? (VW[i] - VW[i - 30]) / SD[i] : 0; const int sdir = !slopeOk ? 0 : slope > 0.2 ? 1 : slope < -0.2 ? -1 : 0;
    const int pg = tm > 960 ? pgap[di] : 0, po = tm > 960 ? ponly[di] : 0;
    const int tr[NQ] = {sdir, pg, pg != 0 && pg == sdir ? pg : 0, po};
    const double A = d.atr; const int vb = std::isnan(d.vix) ? -1 : d.vix < 15 ? 0 : d.vix < 20 ? 1 : 2;
    for (int lv = -1; lv <= 1; ++lv) { const double L = VW[i] + lv * SD[i];
      for (int q = 0; q < 2; ++q) { const int dir = q == 0 ? 1 : -1; if (dir * lv < 0) continue; const int li = std::abs(lv);
        const bool wick = dir > 0 ? (s.l[i] <= L && s.c[i] > L && std::min(s.o[i], s.c[i]) - s.l[i] >= 0.5 * rg)
                                  : (s.h[i] >= L && s.c[i] < L && s.h[i] - std::max(s.o[i], s.c[i]) >= 0.5 * rg);
        if (!wick) continue; nSig++;
        const double ext = dir > 0 ? s.l[i] : s.h[i];
        for (int k = 0; k < NWK; ++k) {
          size_t j0 = i + 1; double E = s.c[i];
          if (k == 1) { const double trig = dir > 0 ? s.h[i] + tick : s.l[i] - tick; bool hit = false;
            for (size_t j = i + 1; j <= i + 3 && s.day_of[j] == di; ++j) {
              if (dir > 0 ? s.l[j] <= ext - tick : s.h[j] >= ext + tick) break;
              if (dir > 0 ? s.h[j] >= trig : s.l[j] <= trig) { E = dir > 0 ? std::max((double)s.o[j], trig) : std::min((double)s.o[j], trig); j0 = j + 1; hit = true; break; } }
            if (!hit || j0 >= s.size() || s.day_of[j0] != di) continue; }
          const double st[NS] = {std::max(2.0, dir * (E - ext) + tick), std::max(2.0, dir * (E - (L - dir * 0.5 * SD[i])))};
          for (int g = 0; g < NQ; ++g) {
            const int on = tr[g] == dir ? 0 : (tr[g] == 0 && dir * (s.c[i] - VW[i]) >= 0) ? 1 : -1; if (on < 0) continue;
            for (int o = 0; o < NO; ++o) {
              if (o > 0 && !d.flow) continue;
              if (o == 2 && !(dir * DL[i] > 0)) continue; if (o == 3 && !(dir * DL[i] < 0)) continue;
              for (int si = 0; si < NS; ++si) for (int x = 0; x < NX; ++x) {
                int64_t& b = busy[li][k][g][o][si][x][on]; if (s.t[i] < b) continue;
                const double fx = x == 1 ? 2 * st[si] : 0;
                const double r = sim(j0, E, dir, st[si], fx); if (std::isnan(r)) continue; b = s.t[xj];
                if (tradesf && on == 0 && li == dc[0] && k == dc[1] && g == dc[2] && o == dc[3] && si == dc[4] && x == dc[5])
                  fprintf(tradesf, "%d,%lld,%d,%.2f,%.2f,%.2f,%.2f,%lld,%.2f,%.2f,%.1f,%.2f,%d\n", d.date, (long long)s.t[j0 - 1], dir, E, VW[i], SD[i], E - dir * st[si],
                          (long long)s.t[xj], xp, r, A, L, lv);
                double tw = 0; int nt = 0;
                for (int z = 0; z < 10 && nt < 5; ++z) { const int od = good[rng() % good.size()]; if (od == di) continue; const long j = barAt(od, tm); if (j < 0 || j + 1 >= (long)s.size()) continue;
                  const double A2 = s.days[od].atr; const double u = sim(j + 1, s.c[j], dir, std::max(st[si] / A * A2, 1.0), fx > 0 ? std::max(fx / A * A2, 0.5) : 0);
                  if (std::isnan(u)) continue; nt++; tw += u / A2 * Anow - cost; }
                const double net = r / A * Anow - cost; Acc& a = acc[li][k][g][o][si][x][on];
                a.s += net; a.n++; a.w += net > 0; (net > 0 ? a.gw : a.gl) += std::fabs(net);
                const int er = era(d.date / 10000); a.m[er] += net; a.c[er]++; if (vb >= 0) { a.vs[vb] += net; a.vc[vb]++; }
                if (nt) { a.tw += net - tw / nt; a.ny++; } } } } } } } }
  printf("Wick through VWAP / 1 SD on the trend side, trend from path / gap / slope, order-flow filter, VIX buckets — %s 1m NY, 2010-07 → 2026-10-23. Cost %.2f. ATR %.0f. wicks %ld\n", sym.c_str(), cost, Anow, nSig);
  printf("CSV: level,wick,trend,flow,stop,exit,n,net,win,pf,per_yr,e1015,e1620,e2122,e2324,e2526,twin,off_n,off_net,vix_lt15,vix_15_20,vix_ge20,pass\n");
  auto mean = [](double a, double c) { return c >= 15 ? std::to_string(a / c) : std::string(""); };
  for (int li = 0; li < NL; ++li) for (int k = 0; k < NWK; ++k) for (int g = 0; g < NQ; ++g) for (int o = 0; o < NO; ++o) for (int si = 0; si < NS; ++si) for (int x = 0; x < NX; ++x) {
    const Acc& a = acc[li][k][g][o][si][x][0]; const Acc& f = acc[li][k][g][o][si][x][1]; const Acc& b1 = acc[li][k][g][1][si][x][0]; if (a.n < 1) continue;
    bool pass = a.s > 0 && a.ny > 0 && a.tw > 0;
    if (o == 0) { pass = pass && a.n >= 150 && (f.n < 1 || a.s / a.n > f.s / f.n); const double e21 = a.m[2] + a.m[3]; const double c21 = a.c[2] + a.c[3];
      for (int z : {0, 1, 4}) if (a.c[z] < 15 || a.m[z] <= 0) pass = false; if (c21 < 15 || e21 <= 0) pass = false; }
    else if (o == 2) { pass = pass && a.n >= 100 && b1.n > 0 && a.s / a.n > b1.s / b1.n; for (int z : {3, 4}) if (a.c[z] < 15 || a.m[z] <= 0) pass = false; }
    else pass = false;
    printf("%s,%s,%s,%s,%s,%s,%.0f,%.3f,%.1f,%.2f,%.0f", LNm[li], KN[k], QN[g], ON[o], SN[si], XN[x], a.n, a.s / a.n, 100 * a.w / a.n, a.gl > 0 ? a.gw / a.gl : 99.0, a.n / 16.3);
    for (int z = 0; z < 5; ++z) printf(",%s", mean(a.m[z], a.c[z]).c_str());
    printf(",%.3f,%.0f,%.3f", a.ny ? a.tw / a.ny : NAN, f.n, f.n ? f.s / f.n : NAN);
    for (int z = 0; z < 3; ++z) printf(",%s", mean(a.vs[z], a.vc[z]).c_str());
    printf(",%s\n", pass ? "PASS" : ""); }
  if (tradesf) fclose(tradesf);
  return 0;
}
