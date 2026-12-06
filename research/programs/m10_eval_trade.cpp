// 2026-11-29 m10_eval_trade.cpp — research/preregistered/2026-11-29_m10_eval_trade.md. The 10:00 momentum side (hold_m1_1000 /
// m10_validate.py side(): 46 one-minute closes ending 09:59, efficiency ratio >= 0.3, 09:59 close on the move's side of the 09:30-09:59
// VWAP and of the 09:30 open) as the ONE evaluation trade of the day on a Lucid Pro 50K evaluation. Account logic copied from
// sniper_good_day.cpp: +$3,000 target, $2,000 EOD trailing floor locking at +$100 (an intraday touch fails), DLL $1,200, fee $103.20,
// 60 trading days. Entry at the 10:00 bar open, held to +$3,000 / day stop / floor / 15:55 (exit at the 15:55 bar open).
// Control: the same signal days, coin-flip direction, mean of 20 seeds.
// Usage: m10_eval_trade CACHE_DIR [ATR_TARGET | 0 = unscaled | omitted = the cache's last ATR] [WF_TRADES_CSV for a parity check].
// Read-only. tday_min = minutes since 18:00 ET: 09:30 = 930, 09:59 = 959, 10:00 = 960, 15:55 = 1315.
#include "research/meta.hpp"
#include <cstdio>
#include <fstream>
#include <map>
#include <random>
#include <sstream>
using namespace lab;
enum { NL = 4, NQ = 2, NSEED = 20 };
static const double LS[NL] = {1200, 1000, 750, 500};
int main(int argc, char** argv) {
  if (argc < 2) { fprintf(stderr, "usage: m10_eval_trade CACHE_DIR [ATR] [WF_TRADES_CSV]\n"); return 2; }
  const std::string cache = argv[1]; const double ptv = 20, cost = 1.5, fee = 103.2;
  std::set<int> fomc; paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw(cache, "NQ", s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix);
  struct DB { int date; double atr; int dir; std::vector<double> O, H, L, C; std::vector<int> TM; };
  std::vector<DB> days; int nsig = 0;
  for (auto& d : s.days) {
    if (!d.ok || d.rollwin || !(d.atr > 0)) continue;
    DB z{d.date, d.atr, 0, {}, {}, {}, {}, {}};
    int i59 = -1, i30 = -1;
    for (int i = d.b0; i < d.b1; ++i) { const int tm = tday_min(s.t[i]);
      if (tm == 930 && i30 < 0) i30 = i;
      if (tm == 959) i59 = i;
      if (tm < 960 || tm >= 1320) continue;                       // trade bars from the 10:00 bar on
      z.O.push_back(s.o[i]); z.H.push_back(s.h[i]); z.L.push_back(s.l[i]); z.C.push_back(s.c[i]); z.TM.push_back(tm); }
    if (z.O.size() < 340 || z.TM[0] != 960) continue;
    if (i59 >= 45 && i30 >= 0 && i30 <= i59) {
      const double mv = s.c[i59] - s.c[i59 - 45]; double path = 0;
      for (int i = i59 - 44; i <= i59; ++i) path += std::fabs(s.c[i] - s.c[i - 1]);
      const double er = path > 0 ? std::fabs(mv) / path : 0;
      double pv = 0, vv = 0; for (int i = i30; i <= i59; ++i) { const double tp = (s.h[i] + s.l[i] + s.c[i]) / 3.0; pv += tp * s.v[i]; vv += s.v[i]; }
      const double vw = vv > 0 ? pv / vv : s.c[i59], px = s.c[i59], op = s.o[i30];
      const int ms = mv > 0 ? 1 : mv < 0 ? -1 : 0;
      if (ms && er >= 0.3 && (px - vw) * ms > 0 && (px - op) * ms > 0) { z.dir = ms; nsig++; } }
    days.push_back(std::move(z)); }
  const bool unscaled = argc > 2 && atof(argv[2]) == 0;
  const double Anow = argc > 2 ? atof(argv[2]) : days.back().atr;
  const size_t lastStart = days.size() > 60 ? days.size() - 60 : 0;
  printf("10:00 MOMENTUM AS THE EVALUATION TRADE — Lucid Pro 50K ($3,000 / $2,000 EOD trailing, lock +$100, DLL $1,200, fee $%.2f)\n", fee);
  printf("NQ %zu NY days %d → %d · %d signal days · starts 2014-01 → %d (60-day windows) · points %s · cost %.1f pts / NQ · coin flip = mean of %d seeds\n",
         days.size(), days.front().date, days.back().date, nsig, days[lastStart].date,
         unscaled ? "UNSCALED" : ("at ATR " + std::to_string((int)std::lround(Anow)) + (argc > 2 ? "" : " (the cache's last ATR14)")).c_str(), cost, NSEED);
  { std::map<int, int> sy; for (auto& z : days) if (z.dir) sy[z.date / 10000]++;
    printf("signal days per year:"); for (auto& [y, n] : sy) printf(" %d:%d", y, n); printf("\n"); }
  if (argc > 3) {   // parity with the edge_lab walk-forward trade list (date, entry_epoch, dir, ...)
    std::ifstream f(argv[3]); std::string ln; std::getline(f, ln); std::map<int, int> wf;
    while (std::getline(f, ln)) { std::stringstream ss(ln); std::string a, b, x, c; std::getline(ss, a, ','); std::getline(ss, b, ','); std::getline(ss, x, ','); std::getline(ss, c, ','); wf[atoi(a.c_str())] = atoi(c.c_str()); }
    int both = 0, same = 0, onlyMine = 0, onlyWf = 0; const int d0 = wf.empty() ? 0 : wf.begin()->first, d1 = wf.empty() ? 0 : wf.rbegin()->first;
    std::set<int> mine; for (auto& z : days) if (z.dir && z.date >= d0 && z.date <= d1) { mine.insert(z.date); auto it = wf.find(z.date);
      if (it == wf.end()) onlyMine++; else { both++; same += it->second == z.dir; } }
    for (auto& [dt, dr] : wf) if (!mine.count(dt)) onlyWf++;
    printf("parity vs %s (%d → %d): both %d (same side %d) · only here %d · only in the list %d\n", argv[3], d0, d1, both, same, onlyMine, onlyWf); }
  printf("eras: E1 starts 2014-19 · E2 2020-24 · LATER 2025-11 →\n");
  struct Res { double pass = 0, fail = 0, first = 0, att = 0, ep[3] = {0, 0, 0}; int es[3] = {0, 0, 0}, starts = 0; std::vector<int> dtp; };
  auto run = [&](bool cf, int ls, int qz, unsigned seed) {
    Res r; std::mt19937 rng(seed); std::vector<int> flip(days.size()); for (auto& x : flip) x = (rng() & 1) ? 1 : -1;
    for (size_t s0 = 0; s0 <= lastStart; ++s0) { if (days[s0].date < 20140101) continue; r.starts++;
      const int e = days[s0].date >= 20251101 ? 2 : days[s0].date >= 20200101 ? 1 : 0; r.es[e]++;
      double bal = 0, peak = 0, floor = -2000; int tries = 0; bool done = false;
      for (size_t di = s0; di < days.size() && di < s0 + 60 && !done; ++di) { const DB& z = days[di]; if (!z.dir) continue;
        const int dir = cf ? flip[di] : z.dir; const double f = unscaled ? 1.0 : Anow / z.atr, en = z.O[0], per = qz * ptv;
        tries++; double dp = 0; int out = 0;
        auto pnl = [&](double px) { return (dir * (px - en) * f - cost) * per; };
        for (size_t j = 0; j < z.C.size(); ++j) {
          if (z.TM[j] >= 1315) { dp = pnl(z.O[j]); break; }
          const double worst = pnl(dir > 0 ? z.L[j] : z.H[j]), best = pnl(dir > 0 ? z.H[j] : z.L[j]);
          if (bal + worst <= floor) { out = -1; break; }
          if (worst <= -LS[ls]) { dp = -LS[ls]; break; }
          if (bal + best >= 3000) { out = 1; break; }
          dp = pnl(z.C[j]); }
        if (out == -1) { r.fail++; done = true; break; }
        if (out == 1) { r.pass++; r.ep[e]++; r.first += tries == 1; r.dtp.push_back((int)(di - s0 + 1)); r.att += tries; done = true; break; }
        bal += dp; peak = std::max(peak, bal); floor = std::max(floor, std::min(peak - 2000, 100.0)); if (bal <= floor) { r.fail++; done = true; break; } } }
    return r; };
  auto pct = [](double a, double b) { return b > 0 ? 100.0 * a / b : 0.0; };
  double fz[2] = {-1, -1}, fzE[2][3] = {{0, 0, 0}, {0, 0, 0}}; int nLater = 0;
  for (int qz = 1; qz <= NQ; ++qz) { printf("\n######## %d NQ ($%.0f per point; +$3,000 = %.0f pts at the scaled ATR)\n", qz, qz * ptv, 3000 / (qz * ptv));
    for (int q = 0; q < 2; ++q) for (int ls = 0; ls < NL; ++ls) {
      const int ns = q ? NSEED : 1; double P = 0, F = 0, FI = 0, A = 0, EP[3] = {0, 0, 0}; int ES[3] = {0, 0, 0}, S = 0; std::vector<int> dt;
      for (int sd = 0; sd < ns; ++sd) { Res r = run(q == 1, ls, qz, 20261129u + sd); P += r.pass; F += r.fail; FI += r.first; A += r.att; S += r.starts;
        for (int e = 0; e < 3; ++e) { EP[e] += r.ep[e]; ES[e] += r.es[e]; } dt.insert(dt.end(), r.dtp.begin(), r.dtp.end()); }
      std::sort(dt.begin(), dt.end()); const double pp = pct(P, S);
      if (qz == 1 && ls == 2) { fz[q] = pp; for (int e = 0; e < 3; ++e) fzE[q][e] = pct(EP[e], ES[e]); nLater = ES[2] / ns; }
      printf("  %-18s day stop -$%-4.0f PASS %3.0f%% (1st try %3.0f%%) · FAIL %3.0f%% · open %3.0f%% · median %3d days · %.1f trades/pass · fee/pass $%4.0f · E1 %3.0f%% E2 %3.0f%% LATER %3.0f%% (n %d)\n",
             q ? "coin flip (same days)" : "10:00 momentum side", LS[ls], pp, pct(FI, S), pct(F, S), pct(S - P - F, S), dt.empty() ? -1 : dt[dt.size() / 2],
             P ? A / P : 0.0, pp > 0 ? fee * 100.0 / pp : 0.0, pct(EP[0], ES[0]), pct(EP[1], ES[1]), pct(EP[2], ES[2]), ES[2] / ns); } }
  printf("\nFROZEN RULE (10:00 side · 1 NQ · day stop -$750) %s: PASS %.1f%% vs coin flip %.1f%% · E1 %.1f/%.1f · E2 %.1f/%.1f · LATER %.1f/%.1f (n %d)\n",
         unscaled ? "unscaled" : ("at ATR " + std::to_string((int)std::lround(Anow))).c_str(), fz[0], fz[1], fzE[0][0], fzE[1][0], fzE[0][1], fzE[1][1], fzE[0][2], fzE[1][2], nLater);
  printf("checks: 1 PASS >= 50%% %s · 2 beats coin flip by >= 10 pts %s · 3 LATER beats coin flip by >= 10 pts with n >= 100 %s\n",
         fz[0] >= 50 ? "ok" : "NO", fz[0] - fz[1] >= 10 ? "ok" : "NO", (fzE[0][2] - fzE[1][2] >= 10 && nLater >= 100) ? "ok" : "NO");
  return 0;
}
