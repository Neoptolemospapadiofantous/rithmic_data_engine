// 2026-11-29 sniper_good_day.cpp — research/preregistered/2026-11-29_sniper_good_day.md (founder: "a sniper trade which either gets
// us to funded or close"). pass_good_day.cpp (2026-10-21) re-run on the refreshed cache (bars to 2026-11-27) under Lucid Pro 50K
// evaluation rules: +$3,000 target, $2,000 EOD trailing floor locking at +$100 (an intraday touch fails — conservative), daily loss
// limit $1,200 (day stops are all inside it), no evaluation consistency rule, fee $103.20. Adds the G2 coin-flip control (20 seeds),
// a LATER era (starts 2025-11 →, after the October test's starts) and an ATR-200 sensitivity. Same trade logic as pass_good_day.cpp.
// Usage: sniper_good_day CACHE_DIR [ATR_OVERRIDE]. Read-only. tday_min = minutes since 18:00 ET: 10:00 = 960, 10:30 = 990, 15:55 = 1315.
#include "research/meta.hpp"
#include <cstdio>
#include <random>
using namespace lab;
enum { NT = 3, NG = 4, NL = 4, NQ = 2, NSEED = 20 };
static const int TT[NT] = {960, 990, 1020};
static const char* TN[NT] = {"10:00", "10:30", "11:00"};
static const char* GN[NG] = {"G1 straight+0.25ATR", "G2 straight70+0.5ATR", "CF1 G1 coin-flip", "CF2 G2 coin-flip"};
static const double LS[NL] = {1200, 1000, 750, 500};
int main(int argc, char** argv) {
  if (argc < 2) { fprintf(stderr, "usage: sniper_good_day CACHE_DIR [ATR]\n"); return 2; }
  const std::string cache = argv[1]; const double ptv = 20, cost = 1.5, fee = 103.2;
  std::set<int> fomc; paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw(cache, "NQ", s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix);
  struct DB { int date; double atr; std::vector<double> O, H, L, C; std::vector<int> TM; };
  std::vector<DB> days;
  for (auto& d : s.days) { if (!d.ok || d.rollwin || !(d.atr > 0)) continue; DB z{d.date, d.atr, {}, {}, {}, {}, {}};
    for (int i = d.b0; i < d.b1; ++i) { const int tm = tday_min(s.t[i]); if (tm < 930 || tm >= 1320) continue; z.O.push_back(s.o[i]); z.H.push_back(s.h[i]); z.L.push_back(s.l[i]); z.C.push_back(s.c[i]); z.TM.push_back(tm); }
    if (z.O.size() >= 370) days.push_back(std::move(z)); }
  const double Anow = argc > 2 ? atof(argv[2]) : days.back().atr;
  const size_t lastStart = days.size() > 60 ? days.size() - 60 : 0;
  // per day and time: signal for G1 / G2 and the move's direction
  struct Sg { bool g1[NT], g2[NT]; int dir[NT]; size_t k[NT]; };
  std::vector<Sg> sg(days.size());
  for (size_t di = 0; di < days.size(); ++di) { const DB& z = days[di]; Sg& g = sg[di]; const double A = z.atr;
    for (int t = 0; t < NT; ++t) { g.g1[t] = g.g2[t] = false; g.dir[t] = 0; g.k[t] = 0;
      double hi = -1e18, lo = 1e18; size_t k = 0; for (; k < z.C.size() && z.TM[k] < TT[t]; ++k) { hi = std::max(hi, z.H[k]); lo = std::min(lo, z.L[k]); }
      if (k == 0 || k >= z.C.size()) continue; const size_t ke = k - 1; g.k[t] = ke; const double mv = z.C[ke] - z.O[0], path = hi > lo ? std::fabs(mv) / (hi - lo) : 0;
      const int dir = mv > 0 ? 1 : mv < 0 ? -1 : 0; if (!dir) continue; g.dir[t] = dir;
      g.g1[t] = path >= 0.55 && std::fabs(mv) >= 0.25 * A; g.g2[t] = path >= 0.70 && std::fabs(mv) >= 0.5 * A; } }
  printf("SNIPER — good-day pass on a Lucid Pro 50K evaluation ($3,000 / $2,000 EOD trailing, lock +$100, DLL $1,200, fee $%.2f)\n", fee);
  printf("NQ %zu NY days %d → %d · starts 2014-01 → %d (60-day windows) · points at ATR %.0f · cost %.1f pts / NQ · coin flip = mean of %d seeds\n",
         days.size(), days.front().date, days.back().date, days[lastStart].date, Anow, cost, NSEED);
  printf("eras: E1 starts 2014-19 · E2 2020-24 · LATER 2025-11 → (after the 2026-10-21 test's last start)\n");
  struct Res { double pass = 0, fail = 0, first = 0, att = 0, ep[3] = {0, 0, 0}; int es[3] = {0, 0, 0}, starts = 0; std::vector<int> dtp; };
  auto run = [&](int t, int q, int ls, int qz, unsigned seed) {
    Res r; std::mt19937 rng(seed); std::vector<int> flip(days.size()); for (auto& x : flip) x = (rng() & 1) ? 1 : -1;
    for (size_t s0 = 0; s0 <= lastStart; ++s0) { if (days[s0].date < 20140101) continue; r.starts++;
      const int e = days[s0].date >= 20251101 ? 2 : days[s0].date >= 20200101 ? 1 : 0; r.es[e]++;
      double bal = 0, peak = 0, floor = -2000; int tries = 0; bool done = false;
      for (size_t di = s0; di < days.size() && di < s0 + 60 && !done; ++di) { const Sg& g = sg[di];
        const bool on = (q == 0 || q == 2) ? g.g1[t] : g.g2[t]; if (!on) continue;
        const int dir = q >= 2 ? flip[di] : g.dir[t]; const DB& z = days[di]; const size_t k0 = g.k[t];
        const double f = Anow / z.atr, en = z.C[k0], per = qz * ptv; tries++; double dp = 0; int out = 0;
        for (size_t j = k0 + 1; j < z.C.size(); ++j) { auto pnl = [&](double px) { return (dir * (px - en) * f - cost) * per; };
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
  double frozen = -1, frozenCF = -1, frozenE[3] = {0, 0, 0};
  for (int qz = 1; qz <= NQ; ++qz) { printf("\n######## %d NQ ($%.0f per point; +$3,000 = %.0f pts)\n", qz, qz * ptv, 3000 / (qz * ptv));
    for (int t = 0; t < NT; ++t) for (int q = 0; q < NG; ++q) for (int ls = 0; ls < NL; ++ls) {
      const int ns = q >= 2 ? NSEED : 1; double P = 0, F = 0, FI = 0, A = 0, EP[3] = {0, 0, 0}; int ES[3] = {0, 0, 0}, S = 0; std::vector<int> dt;
      for (int sd = 0; sd < ns; ++sd) { Res r = run(t, q, ls, qz, 20261129u + sd); P += r.pass; F += r.fail; FI += r.first; A += r.att; S += r.starts;
        for (int e = 0; e < 3; ++e) { EP[e] += r.ep[e]; ES[e] += r.es[e]; } dt.insert(dt.end(), r.dtp.begin(), r.dtp.end()); }
      std::sort(dt.begin(), dt.end()); const double pp = pct(P, S);
      if (qz == 1 && t == 1 && ls == 2 && q == 1) { frozen = pp; for (int e = 0; e < 3; ++e) frozenE[e] = pct(EP[e], ES[e]); }
      if (qz == 1 && t == 1 && ls == 2 && q == 3) frozenCF = pp;
      printf("  %s %-21s day stop -$%-4.0f PASS %3.0f%% (1st try %3.0f%%) · FAIL %3.0f%% · open %3.0f%% · median %3d days · %.1f trades/pass · fee/pass $%4.0f · E1 %3.0f%% E2 %3.0f%% LATER %3.0f%% (n %d)\n",
             TN[t], GN[q], LS[ls], pp, pct(FI, S), pct(F, S), pct(S - P - F, S), dt.empty() ? -1 : dt[dt.size() / 2], P ? A / P : 0.0,
             pp > 0 ? fee * 100.0 / pp : 0.0, pct(EP[0], ES[0]), pct(EP[1], ES[1]), pct(EP[2], ES[2]), ES[2] / ns); } }
  printf("\nFROZEN RULE (10:30 · G2 · 1 NQ · day stop -$750) at ATR %.0f: PASS %.1f%% · coin flip %.1f%% · E1 %.1f%% · E2 %.1f%% · LATER %.1f%%\n",
         Anow, frozen, frozenCF, frozenE[0], frozenE[1], frozenE[2]);
  printf("checks: 1 PASS >= 50%% %s · 2 beats coin flip by >= 10 pts %s · 3 every era >= 50%% %s · (4 needs the ATR-200 run)\n",
         frozen >= 50 ? "ok" : "NO", frozen - frozenCF >= 10 ? "ok" : "NO", (frozenE[0] >= 50 && frozenE[1] >= 50 && frozenE[2] >= 50) ? "ok" : "NO");
  return 0;
}
