// 2026-10-30 wick_regime.cpp (founder: "what about leaving a level with a wick … when we are mean reversing on the day we buy low sell
// high, when we are trend following we buy or sell depending on the vwap from a level"). Fixed before the run:
//  LEVELS  session VWAP (typical price × volume) and ± 1 / ± 2 SD bands (volume-weighted SD). Anchor = each session's own open (Asia
//          18:00, London 03:00, NY 09:30), armed 30 min after. Sessions Asia 18:00-03:00 · London 03:00-09:30 · NY 09:30-15:55.
//  WICK    a 1m bar pokes THROUGH the level and closes back on the other side, wick ≥ half the bar's range: BUY wick = low ≤ L, close > L,
//          min(open,close) − low ≥ 0.5 × range (SELL mirrored). W1 enter at that bar's close · W2 enter on a stop 1 tick past the wick
//          bar's far end within the next 3 bars (else cancelled). E0 no EMA rule · E1 EMA 7 vs EMA 9 must agree at the wick bar's close.
//  REGIME  known at the wick bar, two measures, each its own cell:
//          G1 VWAP slope over the last 30 min: > +0.2 SD trend up, < −0.2 SD trend down, else mean-reverting.
//          G2 share of this session's 1m closes above VWAP: ≥ 0.8 trend up, ≤ 0.2 trend down, else mean-reverting.
//  SETUPS  MR (mean-reverting day): buy low = BUY wick at −1 / −2 SD, sell high = SELL wick at +1 / +2 SD. Exit X0 target VWAP (live) ·
//          X1 fixed 2R.  TR (trend day): BUY wick at VWAP / +1 SD when trend up, SELL wick at VWAP / −1 SD when trend down (the side of
//          VWAP decides the direction). Exit X0 play out to session end · X1 fixed 2R.
//          CONTROL "off" = the same setup taken on days its regime is NOT met (MR setups on trend days; TR setups on mean-reverting days,
//          direction still from the side of VWAP) — if on ≈ off, the regime split adds nothing.
//  STOP    S1 the wick's extreme ∓ 1 tick (min 2 pts) · S2 the level ∓ 0.5 SD. Stop first when one bar touches stop and target.
//  COST    market NQ 1.5 / ES 0.5 pts, points scaled to today's ATR. Twin = 5 random OTHER days, same minute / side / stop / exit.
//  PASS    n ≥ 150, net > 0 in 2010-15, 2016-20, 2021-24 AND 2025-26, beats its twin, beats its "off" control, same cell net > 0 on ES.
// Usage: wick_regime [NQ|ES]. TRADES=<file> CELL=setup,lvl,wick,ema,reg,stop,exit,sess dumps one "on" cell.
#include "research/meta.hpp"
#include <cstdio>
#include <random>
using namespace lab;
enum { NU = 2, NL = 2, NWK = 2, NE = 2, NG = 2, NS = 2, NX = 2, NW = 3, NO = 2 };
static const char* UN[NU] = {"MR buy low/sell high", "TR with VWAP side"};
static const char* LNm[NU][NL] = {{"1SD", "2SD"}, {"VWAP", "1SD"}};
static const char* KN[NWK] = {"W1 close", "W2 break"};
static const char* EN[NE] = {"E0", "E1 EMA7/9"};
static const char* GN[NG] = {"G1 slope", "G2 side share"};
static const char* SN[NS] = {"S1 wick", "S2 0.5SD"};
static const char* XN[NU][NX] = {{"X0 VWAP", "X1 2R"}, {"X0 play out", "X1 2R"}};
static const char* WN[NW] = {"Asia", "London", "NY"};
static const int W1[NW] = {540, 930, 1315};
struct Acc { double s = 0, raw = 0, n = 0, w = 0, gw = 0, gl = 0, tw = 0, ny = 0, m[4] = {0, 0, 0, 0}, c[4] = {0, 0, 0, 0}; };
int main(int argc, char** argv) {
  const std::string sym = argc > 1 ? argv[1] : "NQ"; const double cost = sym == "ES" ? 0.5 : 1.5, tick = 0.25;
  std::set<int> fomc; paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw("data/edge_lab/cache", sym, s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix);
  std::vector<int> good; for (size_t di = 0; di < s.days.size(); ++di) { const Day& d = s.days[di]; if (d.ok && !d.rollwin && d.atr > 0) good.push_back((int)di); }
  const double Anow = s.days[good.back()].atr;
  auto era = [](int y) { return y <= 2015 ? 0 : y <= 2020 ? 1 : y <= 2024 ? 2 : 3; };
  auto win = [](int tm) { return tm < 540 ? 0 : tm < 930 ? 1 : 2; };
  std::vector<float> E7(s.size()), E9(s.size());
  for (size_t i = 0; i < s.size(); ++i) { const bool rs = i == 0 || s.t[i] - s.t[i - 1] > 1800;
    E7[i] = rs ? s.c[i] : E7[i - 1] + (s.c[i] - E7[i - 1]) * (2.0 / 8); E9[i] = rs ? s.c[i] : E9[i - 1] + (s.c[i] - E9[i - 1]) * (2.0 / 10); }
  std::vector<float> VW(s.size(), NAN), SD(s.size(), NAN), SH(s.size(), NAN); std::vector<int> since(s.size(), -1);
  { double pv = 0, pq = 0, vv = 0, na = 0, nb = 0; int64_t t0 = 0; bool on = false; int prevTm = -1, prevD = -2;
    for (size_t i = 0; i < s.size(); ++i) { const int di = s.day_of[i]; if (di < 0) { on = false; continue; } const int tm = tday_min(s.t[i]);
      const bool reset = di != prevD || (tm >= 540 && prevTm < 540) || (tm >= 930 && prevTm < 930); prevTm = tm; prevD = di;
      if (reset) { pv = pq = vv = na = nb = 0; t0 = s.t[i]; on = true; } if (!on) continue;
      const double p = (s.h[i] + s.l[i] + s.c[i]) / 3.0, v = std::max(1.0f, s.v[i]); pv += p * v; pq += p * p * v; vv += v;
      VW[i] = (float)(pv / vv); SD[i] = (float)std::sqrt(std::max(0.0, pq / vv - (pv / vv) * (pv / vv))); since[i] = (int)((s.t[i] - t0) / 60);
      nb++; na += s.c[i] > VW[i]; SH[i] = (float)(na / nb); } }
  size_t xj = 0; double xp = 0;
  // tk 0 = VWAP live target, 1 = none; fx > 0 fixed target distance
  auto sim = [&](size_t j0, double e, int dir, double stD, int tk, double fx, int wend) -> double {
    const int di = s.day_of[j0 - 1]; const double stP = e - dir * stD;
    for (size_t j = j0; j < s.size() && s.day_of[j] == di; ++j) { xj = j;
      if (tday_min(s.t[j]) >= wend || dir * (s.o[j] - stP) <= 0) { xp = s.o[j]; return dir * (s.o[j] - e); }
      if (dir > 0 ? s.l[j] <= stP : s.h[j] >= stP) { xp = stP; return dir * (stP - e); }
      double tgP = NAN;
      if (fx > 0) tgP = e + dir * fx; else if (tk == 0 && !std::isnan(VW[j - 1])) { tgP = VW[j - 1]; if (dir * (tgP - e) <= 0) { xp = s.o[j]; return dir * (s.o[j] - e); } }
      if (!std::isnan(tgP) && (dir > 0 ? s.h[j] >= tgP : s.l[j] <= tgP)) { xp = tgP; return dir * (tgP - e); } }
    return NAN; };
  auto barAt = [&](int di, int tm) -> long { const Day& d = s.days[di]; for (int i = d.b0; i < d.b1; ++i) if (tday_min(s.t[i]) >= tm) return tday_min(s.t[i]) <= tm + 2 ? i : -1; return -1; };
  FILE* tradesf = getenv("TRADES") ? fopen(getenv("TRADES"), "w") : nullptr; int dc[8] = {1, 0, 0, 0, 0, 0, 0, 2};
  if (getenv("CELL")) sscanf(getenv("CELL"), "%d,%d,%d,%d,%d,%d,%d,%d", &dc[0], &dc[1], &dc[2], &dc[3], &dc[4], &dc[5], &dc[6], &dc[7]);
  static Acc acc[NU][NL][NWK][NE][NG][NS][NX][NW][NO]; static int64_t busy[NU][NL][NWK][NE][NG][NS][NX][NW][NO];
  std::mt19937 rng(20261030); long nSig = 0;
  for (size_t i = 31; i + 4 < s.size(); ++i) {
    const int di = s.day_of[i]; if (di < 0 || s.day_of[i - 1] != di || s.day_of[i + 1] != di) continue; const Day& d = s.days[di];
    if (!d.ok || d.rollwin || !(d.atr > 0) || d.date > 20261023) continue;
    const int tm = tday_min(s.t[i]), w = win(tm);
    if (since[i] < 30 || !(SD[i] > 0) || std::isnan(VW[i]) || tm >= W1[w] - 15) continue;
    const double rg = s.h[i] - s.l[i]; if (rg <= 0) continue;
    const bool slopeOk = s.day_of[i - 30] == di && since[i - 30] >= 0 && since[i - 30] < since[i];
    const double slope = slopeOk ? (VW[i] - VW[i - 30]) / SD[i] : 0;
    int reg[NG]; reg[0] = !slopeOk ? 0 : slope > 0.2 ? 1 : slope < -0.2 ? -1 : 0; reg[1] = SH[i] >= 0.8 ? 1 : SH[i] <= 0.2 ? -1 : 0;   // 0 = MR
    const double A = d.atr;
    for (int lv = -2; lv <= 2; ++lv) {
      const double L = VW[i] + lv * SD[i];
      for (int q = 0; q < 2; ++q) { const int dir = q == 0 ? 1 : -1;
        const bool wick = dir > 0 ? (s.l[i] <= L && s.c[i] > L && std::min(s.o[i], s.c[i]) - s.l[i] >= 0.5 * rg)
                                  : (s.h[i] >= L && s.c[i] < L && s.h[i] - std::max(s.o[i], s.c[i]) >= 0.5 * rg);
        if (!wick) continue;
        // which setup / level slot is this?
        int u = -1, li = -1;
        if (dir * lv <= -1) { u = 0; li = std::abs(lv) - 1; }                    // MR: buy at −1/−2, sell at +1/+2
        else if (dir * lv >= 0 && dir * lv <= 1) { u = 1; li = std::abs(lv); }   // TR: buy at VWAP/+1, sell at VWAP/−1
        if (u < 0) continue; nSig++;
        const double ext = dir > 0 ? s.l[i] : s.h[i];
        for (int k = 0; k < NWK; ++k) {
          size_t j0 = i + 1; double E = s.c[i];
          if (k == 1) { const double trig = dir > 0 ? s.h[i] + tick : s.l[i] - tick; bool hit = false;
            for (size_t j = i + 1; j <= i + 3 && s.day_of[j] == di; ++j) {
              if (dir > 0 ? s.l[j] <= ext - tick : s.h[j] >= ext + tick) break;   // stopped before the break: cancel
              if (dir > 0 ? s.h[j] >= trig : s.l[j] <= trig) { E = dir > 0 ? std::max((double)s.o[j], trig) : std::min((double)s.o[j], trig); j0 = j + 1; hit = true; break; } }
            if (!hit || j0 >= s.size() || s.day_of[j0] != di) continue; }
          const double st[NS] = {std::max(2.0, dir * (E - ext) + tick), std::max(2.0, dir * (E - (L - dir * 0.5 * SD[i])))};
          for (int e = 0; e < NE; ++e) { if (e == 1 && dir * (E7[i] - E9[i]) <= 0) continue;
            for (int g = 0; g < NG; ++g) {
              const bool onReg = u == 0 ? reg[g] == 0 : reg[g] == dir;
              const bool offReg = u == 0 ? reg[g] != 0 : (reg[g] == 0 && dir * (s.c[i] - VW[i]) >= 0);
              const int o = onReg ? 0 : offReg ? 1 : -1; if (o < 0) continue;
              for (int si = 0; si < NS; ++si) for (int x = 0; x < NX; ++x) {
                int64_t& b = busy[u][li][k][e][g][si][x][w][o]; if (s.t[i] < b) continue;
                const double fx = x == 1 ? 2 * st[si] : 0; const int tk = (x == 0 && u == 0) ? 0 : 1;
                const double r = sim(j0, E, dir, st[si], tk, fx, W1[w]); if (std::isnan(r)) continue; b = s.t[xj];
                if (tradesf && o == 0 && u == dc[0] && li == dc[1] && k == dc[2] && e == dc[3] && g == dc[4] && si == dc[5] && x == dc[6] && w == dc[7])
                  fprintf(tradesf, "%d,%lld,%d,%.2f,%.2f,%.2f,%.2f,%lld,%.2f,%.2f,%.1f,%.2f,%d\n", d.date, (long long)s.t[j0 - 1], dir, E, VW[i], SD[i], E - dir * st[si],
                          (long long)s.t[xj], xp, r, A, L, lv);
                const double tgD = x == 1 ? fx : tk == 0 ? std::max(0.0, dir * (VW[i] - E)) : 0;
                double tw = 0; int nt = 0;
                for (int z = 0; z < 10 && nt < 5; ++z) { const int od = good[rng() % good.size()]; if (od == di) continue; const long j = barAt(od, tm); if (j < 0 || j + 1 >= (long)s.size()) continue;
                  const double A2 = s.days[od].atr; const double uu = sim(j + 1, s.c[j], dir, std::max(st[si] / A * A2, 1.0), 1, tgD > 0 ? std::max(tgD / A * A2, 0.5) : 0, W1[w]);
                  if (std::isnan(uu)) continue; nt++; tw += uu / A2 * Anow - cost; }
                const double net = r / A * Anow - cost; Acc& a = acc[u][li][k][e][g][si][x][w][o];
                a.s += net; a.raw += r / A * Anow; a.n++; a.w += net > 0; (net > 0 ? a.gw : a.gl) += std::fabs(net);
                const int er = era(d.date / 10000); a.m[er] += net; a.c[er]++; if (nt) { a.tw += net - tw / nt; a.ny++; } } } } } } } }
  printf("Wick off a VWAP level, regime-split (MR buy low / sell high · TR with the VWAP side) — %s 1m, 2010-07 → 2026-10-23. Cost %.2f. ATR %.0f. wicks %ld\n", sym.c_str(), cost, Anow, nSig);
  printf("CSV: setup,level,wick,ema,regime,stop,exit,session,n,net,win,pf,per_yr,e1015,e1620,e2124,e2526,twin,off_n,off_net,pass\n");
  for (int u = 0; u < NU; ++u) for (int li = 0; li < NL; ++li) for (int k = 0; k < NWK; ++k) for (int e = 0; e < NE; ++e) for (int g = 0; g < NG; ++g)
  for (int si = 0; si < NS; ++si) for (int x = 0; x < NX; ++x) for (int w = 0; w < NW; ++w) {
    const Acc& a = acc[u][li][k][e][g][si][x][w][0]; const Acc& f = acc[u][li][k][e][g][si][x][w][1]; if (a.n < 1) continue;
    bool pass = a.n >= 150 && a.s > 0 && a.ny > 0 && a.tw > 0 && (f.n < 1 || a.s / a.n > f.s / f.n);
    printf("%s,%s,%s,%s,%s,%s,%s,%s,%.0f,%.3f,%.1f,%.2f,%.0f", UN[u], LNm[u][li], KN[k], EN[e], GN[g], SN[si], XN[u][x], WN[w], a.n, a.s / a.n, 100 * a.w / a.n, a.gl > 0 ? a.gw / a.gl : 99.0, a.n / 16.3);
    for (int z = 0; z < 4; ++z) { const bool ok = a.c[z] >= 15; if (!ok || a.m[z] <= 0) pass = false; printf(",%s", ok ? std::to_string(a.m[z] / a.c[z]).c_str() : ""); }
    printf(",%.3f,%.0f,%.3f,%s\n", a.ny ? a.tw / a.ny : NAN, f.n, f.n ? f.s / f.n : NAN, pass ? "PASS" : ""); }
  if (tradesf) fclose(tradesf);
  return 0;
}
