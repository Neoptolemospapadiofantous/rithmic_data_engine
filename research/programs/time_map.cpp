// 2026-10-30 time_map.cpp (founder: "test to see what works on what time"). One fixed map: every 30-min slot of the trading day
// (18:00 → 15:55 ET, 45 slots) × 10 simple setups × 2 exits, NQ and ES 1m, 2010-07 → 2026-10-23. Everything fixed before the run:
//  VWAP    each session's own (Asia 18:00, London 03:00, NY 09:30), typical price × volume, volume-weighted SD; usable 5 min after the
//          session open. slope = VWAP now − VWAP min(30, minutes since open) ago, in SD. EMA 7 / 9 on 1m closes.
//  SETUPS  (entry = market at the signal bar's close; one position per cell; no entry in a session's last 15 min)
//          (one position per setup × exit × SLOT — each slot is its own strategy, so a held trade does not block later slots)
//          F1 trend wick   wick through VWAP / the ±1 SD band on the slope side (|slope| > 0.2), close back, wick ≥ half the bar
//          F2 fade wick    wick through ±2 SD, close back inside → fade toward VWAP
//          F3 leave VWAP   price touched VWAP (± 0.1 SD) in the last 10 bars, now closes 0.25 SD away, EMA 7/9 and slope agree
//          F4 momentum     first bar of the slot: go with the last 30 min's move (if ≥ 0.05 daily ATR)
//          F5 reversal     same bar, against that move
//          F6 range break  first close beyond the prior 30 min's high / low in the slot → go with it
//          F7 range fade   same signal → fade it
//          F8 EMA cross    EMA 7 crosses EMA 9, price on the same side of VWAP
//          F9 VWAP cross   close crosses VWAP → go that way
//          F10 VWAP fade   same signal → fade it
//  EXITS   stop 0.10 × daily ATR (≈ 30 NQ pts today) · X1 target 2R, flat after 60 min · X2 no target, hold to the session end.
//  COST    NQ 1.5 / ES 0.5 pts, points scaled to today's ATR. Twin = 5 random OTHER days, same minute / side / stop / exit.
//  STAGES  DISCOVER 2010-07 → 2018: n ≥ 100, net > 0, t ≥ 2. CONFIRM 2019 → 2024: net > 0 and beats twin. HOLDOUT 2025 → 2026-10:
//          net > 0 (one look). ES: the same cell net > 0 on 2019 → 2026. A slot × setup "works" only if it clears all four.
#include "research/meta.hpp"
#include <cstdio>
#include <random>
using namespace lab;
enum { NF = 10, NX = 2, NBk = 46, NP = 3 };
static const char* FN[NF] = {"F1 trend wick", "F2 fade wick", "F3 leave VWAP", "F4 momentum", "F5 reversal", "F6 range break", "F7 range fade",
                             "F8 EMA cross", "F9 VWAP cross", "F10 VWAP fade"};
static const char* XN[NX] = {"X1 2R/60m", "X2 hold"};
struct Acc { double s[NP] = {}, q[NP] = {}, n[NP] = {}, w[NP] = {}, tw[NP] = {}, tn[NP] = {}; };
int main(int argc, char** argv) {
  const std::string sym = argc > 1 ? argv[1] : "NQ"; const double cost = sym == "ES" ? 0.5 : 1.5;
  std::set<int> fomc; paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw("data/edge_lab/cache", sym, s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix);
  std::vector<int> good; for (size_t di = 0; di < s.days.size(); ++di) { const Day& d = s.days[di]; if (d.ok && !d.rollwin && d.atr > 0) good.push_back((int)di); }
  const double Anow = s.days[good.back()].atr;
  auto per = [](int y) { return y <= 2018 ? 0 : y <= 2024 ? 1 : 2; };
  auto send = [](int tm) { return tm < 540 ? 540 : tm < 930 ? 930 : 1315; };
  std::vector<float> E7(s.size()), E9(s.size());
  for (size_t i = 0; i < s.size(); ++i) { const bool rs = i == 0 || s.t[i] - s.t[i - 1] > 1800;
    E7[i] = rs ? s.c[i] : E7[i - 1] + (s.c[i] - E7[i - 1]) * (2.0 / 8); E9[i] = rs ? s.c[i] : E9[i - 1] + (s.c[i] - E9[i - 1]) * (2.0 / 10); }
  std::vector<float> VW(s.size(), NAN), SD(s.size(), NAN); std::vector<int> since(s.size(), -1);
  { double pv = 0, pq = 0, vv = 0; int64_t t0 = 0; bool on = false; int prevTm = -1, prevD = -2;
    for (size_t i = 0; i < s.size(); ++i) { const int di = s.day_of[i]; if (di < 0) { on = false; continue; } const int tm = tday_min(s.t[i]);
      const bool reset = di != prevD || (tm >= 540 && prevTm < 540) || (tm >= 930 && prevTm < 930); prevTm = tm; prevD = di;
      if (reset) { pv = pq = vv = 0; t0 = s.t[i]; on = true; } if (!on) continue;
      const double p = (s.h[i] + s.l[i] + s.c[i]) / 3.0, v = std::max(1.0f, s.v[i]); pv += p * v; pq += p * p * v; vv += v;
      VW[i] = (float)(pv / vv); SD[i] = (float)std::sqrt(std::max(0.0, pq / vv - (pv / vv) * (pv / vv))); since[i] = (int)((s.t[i] - t0) / 60); } }
  size_t xj = 0;
  auto sim = [&](size_t j0, double e, int dir, double stD, int x, int wend) -> double {
    const int di = s.day_of[j0 - 1]; const double stP = e - dir * stD, tgP = e + dir * 2 * stD; const int64_t tEnd = s.t[j0 - 1] + 3600;
    for (size_t j = j0; j < s.size() && s.day_of[j] == di; ++j) { xj = j;
      if (tday_min(s.t[j]) >= wend || (x == 0 && s.t[j] > tEnd) || dir * (s.o[j] - stP) <= 0) return dir * (s.o[j] - e);
      if (dir > 0 ? s.l[j] <= stP : s.h[j] >= stP) return dir * (stP - e);
      if (x == 0 && (dir > 0 ? s.h[j] >= tgP : s.l[j] <= tgP)) return 2 * stD; }
    return NAN; };
  auto barAt = [&](int di, int tm) -> long { const Day& d = s.days[di]; for (int i = d.b0; i < d.b1; ++i) if (tday_min(s.t[i]) >= tm) return tday_min(s.t[i]) <= tm + 2 ? i : -1; return -1; };
  static Acc acc[NF][NX][NBk]; static int64_t busy[NF][NX][NBk]; std::mt19937 rng(20261030);
  int usedBk[NF][2] = {}; int lastBkKey = -1; size_t lastAt = 0;
  for (size_t i = 31; i + 2 < s.size(); ++i) {
    const int di = s.day_of[i]; if (di < 0 || s.day_of[i - 30] != di || s.day_of[i + 1] != di) continue; const Day& d = s.days[di];
    if (!d.ok || d.rollwin || !(d.atr > 0) || d.date > 20261023) continue;
    const int tm = tday_min(s.t[i]); if (tm >= 1315) continue; const int bk = tm / 30, wend = send(tm);
    if (tm >= wend - 15 || since[i] < 5 || !(SD[i] > 0) || std::isnan(VW[i]) || std::isnan(VW[i - 1])) continue;
    const int key = di * 64 + bk; if (key != lastBkKey) { memset(usedBk, 0, sizeof usedBk); lastBkKey = key; }
    const double A = d.atr, stD = std::max(2.0, 0.10 * A), rg = s.h[i] - s.l[i];
    const int lb = std::min(30, since[i]); const double slope = (VW[i] - VW[i - lb]) / SD[i]; const int sdir = slope > 0.2 ? 1 : slope < -0.2 ? -1 : 0;
    if (std::fabs(s.c[i] - VW[i]) <= 0.1 * SD[i] || (s.l[i] <= VW[i] && s.h[i] >= VW[i])) lastAt = i;
    double ph = -1e18, pl = 1e18; for (size_t j = i - 30; j < i; ++j) { ph = std::max(ph, (double)s.h[j]); pl = std::min(pl, (double)s.l[j]); }
    int sig[NF] = {};
    if (rg > 0) for (int lv = -2; lv <= 2; ++lv) { const double L = VW[i] + lv * SD[i];
      const bool bw = s.l[i] <= L && s.c[i] > L && std::min(s.o[i], s.c[i]) - s.l[i] >= 0.5 * rg, sw = s.h[i] >= L && s.c[i] < L && s.h[i] - std::max(s.o[i], s.c[i]) >= 0.5 * rg;
      if ((lv == 0 || lv == 1) && bw && sdir == 1) sig[0] = 1; if ((lv == 0 || lv == -1) && sw && sdir == -1) sig[0] = -1;
      if (lv == -2 && bw) sig[1] = 1; if (lv == 2 && sw) sig[1] = -1; }
    if (lastAt && i - lastAt <= 10 && i != lastAt) for (int dir : {1, -1})
      if (dir * (s.c[i] - (VW[i] + dir * 0.25 * SD[i])) >= 0 && dir * (s.c[i - 1] - (VW[i - 1] + dir * 0.25 * SD[i - 1])) < 0 && dir * (E7[i] - E9[i]) > 0 && sdir == dir) sig[2] = dir;
    if (tm % 30 == 0) { const double mv = s.c[i] - s.c[i - 30]; if (std::fabs(mv) >= 0.05 * A) { sig[3] = mv > 0 ? 1 : -1; sig[4] = -sig[3]; } }
    if (s.c[i] > ph) { sig[5] = 1; sig[6] = -1; } else if (s.c[i] < pl) { sig[5] = -1; sig[6] = 1; }
    for (int dir : {1, -1}) if (dir * (E7[i] - E9[i]) > 0 && dir * (E7[i - 1] - E9[i - 1]) <= 0 && dir * (s.c[i] - VW[i]) > 0) sig[7] = dir;
    for (int dir : {1, -1}) if (dir * (s.c[i] - VW[i]) > 0 && dir * (s.c[i - 1] - VW[i - 1]) <= 0) { sig[8] = dir; sig[9] = -dir; }
    for (int f = 0; f < NF; ++f) { const int dir = sig[f]; if (!dir) continue;
      if ((f == 5 || f == 6) && usedBk[f][dir > 0]) continue; if (f == 5 || f == 6) usedBk[f][dir > 0] = 1;
      for (int x = 0; x < NX; ++x) { if (s.t[i] < busy[f][x][bk]) continue;
        const double r = sim(i + 1, s.c[i], dir, stD, x, wend); if (std::isnan(r)) continue; busy[f][x][bk] = s.t[xj];
        double tw = 0; int nt = 0;
        for (int z = 0; z < 10 && nt < 5; ++z) { const int od = good[rng() % good.size()]; if (od == di) continue; const long j = barAt(od, tm); if (j < 0 || j + 1 >= (long)s.size()) continue;
          const double A2 = s.days[od].atr; const double u = sim(j + 1, s.c[j], dir, std::max(2.0, 0.10 * A2), x, wend); if (std::isnan(u)) continue; nt++; tw += u / A2 * Anow - cost; }
        const double net = r / A * Anow - cost; const int p = per(d.date / 10000); Acc& a = acc[f][x][bk];
        a.s[p] += net; a.q[p] += net * net; a.n[p]++; a.w[p] += net > 0; if (nt) { a.tw[p] += net - tw / nt; a.tn[p]++; } } } }
  printf("Time-of-day map — %s 1m, 2010-07 → 2026-10-23, 10 setups × 2 exits × 30-min slots. Cost %.2f. ATR %.0f\n", sym.c_str(), cost, Anow);
  printf("CSV: slot,setup,exit,n1,net1,t1,win1,twin1,n2,net2,twin2,n3,net3,twin3\n");
  for (int bk = 0; bk < NBk; ++bk) for (int f = 0; f < NF; ++f) for (int x = 0; x < NX; ++x) { const Acc& a = acc[f][x][bk]; if (a.n[0] + a.n[1] + a.n[2] < 1) continue;
    const int m0 = bk * 30 + 18 * 60; char slot[16]; snprintf(slot, sizeof slot, "%02d:%02d", (m0 / 60) % 24, m0 % 60);
    const double n1 = a.n[0], mu = n1 ? a.s[0] / n1 : 0, var = n1 > 1 ? (a.q[0] - n1 * mu * mu) / (n1 - 1) : 0, t1 = var > 0 ? mu / std::sqrt(var / n1) : 0;
    printf("%s,%s,%s,%.0f,%.3f,%.2f,%.1f,%.3f", slot, FN[f], XN[x], n1, mu, t1, n1 ? 100 * a.w[0] / n1 : 0, a.tn[0] ? a.tw[0] / a.tn[0] : NAN);
    for (int p = 1; p < 3; ++p) printf(",%.0f,%.3f,%.3f", a.n[p], a.n[p] ? a.s[p] / a.n[p] : NAN, a.tn[p] ? a.tw[p] / a.tn[p] : NAN);
    printf("\n"); }
  return 0;
}
