// 2026-11-01 periodicity.cpp (founder: "want to find strategies that actually have an edge check online and test on data").
// Source: Heston, Korajczyk & Sadka (J. Finance 2010) — a half-hour interval's return continues at the SAME half-hour on later days
// for ~40 days; Haendler, Heston, Korajczyk & Sadka (SSRN 5749704, 2025) — persists out of sample, open = VWAP algos, close = MOC.
// Shown on stocks; never tested here on index futures. Everything below is fixed BEFORE the run:
//  SLOTS   13 RTH half-hours 09:30-10:00 … 15:30-16:00 (the last exits 15:55, Tradeify-legal). Return = slot open → slot close.
//  SIGNAL  for slot h on day d: the mean of slot h's return over the previous N sessions (N = 5 / 10 / 20 / 40), in units of each
//          day's ATR. S1 trade sign(mean) every day · S2 only when |t| of those N returns >= 1.
//  COST    NQ 1.5 / ES 0.5 pts per round trip at the DAY'S price (no today's-ATR scaling — 2026-10-31 lesson). Also shown at the
//          live-measured NQ 3.5 / ES 1.0.
//  DRIFT CONTROL  a slot that drifts up gives mostly long signals, so its "edge" could just be the drift. ex = the trade's gross
//          minus dir × the slot's mean return over the previous 250 sessions (known before the day); the claim is ex > 0.
//  TESTS (fixed) P = POOLED: all 13 slots together, one trade per slot per day (the paper's claim, no slot selection).
//          Per-cell table for reading only; a single cell needs t >= 3.3 on 2011-18 (104 cells, Bonferroni) to count.
//  PASS    pooled S1 or S2 at some N: net > 0 in 2011-18, 2019-24 AND 2025-26, excess vs drift > 0 in all three, and the same on ES.
// Usage: periodicity [NQ|ES]. Read-only on data/edge_lab/cache. tday_min = minutes since 18:00 ET: 09:30 = 930, 16:00 = 1320.
#include "research/meta.hpp"
#include <cstdio>
using namespace lab;
enum { NS = 13, NN = 4, NSIG = 2, NE = 3 };
static const int NV[NN] = {5, 10, 20, 40};
struct Acc { double n = 0, s = 0, s2 = 0, w = 0, ex = 0, live = 0; void add(double v, double e, double lv) { n++; s += v; s2 += v * v; w += v > 0; ex += e; live += lv; }
  double t() const { if (n < 3) return 0; double m = s / n, sd = std::sqrt(std::max(1e-12, s2 / n - m * m)); return m / sd * std::sqrt(n); } };
int main(int argc, char** argv) {
  const std::string sym = argc > 1 ? argv[1] : "NQ"; const double cost = sym == "ES" ? 0.5 : 1.5, live = sym == "ES" ? 1.0 : 3.5;
  std::set<int> fomc; paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw("data/edge_lab/cache", sym, s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix);
  // per day: slot returns in points (NAN if a slot is incomplete)
  std::vector<int> D; std::vector<std::array<double, NS>> R; std::vector<double> A;
  for (size_t di = 0; di < s.days.size(); ++di) { const Day& d = s.days[di]; if (!d.ok || d.rollwin || !(d.atr > 0)) continue;
    std::array<double, NS> r; r.fill(NAN); std::array<long, NS> io, ic; io.fill(-1); ic.fill(-1);
    for (int i = d.b0; i < d.b1; ++i) { const int tm = tday_min(s.t[i]); if (tm < 930 || tm >= 1320) continue; const int h = (tm - 930) / 30;
      if (h == 12 && tm >= 1315) continue;                       // last slot exits at the 15:55 close
      if ((tm - 930) % 30 == 0) io[h] = i; ic[h] = i; }
    for (int h = 0; h < NS; ++h) if (io[h] >= 0 && ic[h] >= io[h] && ic[h] - io[h] >= (h == 12 ? 20 : 25)) r[h] = s.c[ic[h]] - s.o[io[h]];
    D.push_back(d.date); R.push_back(r); A.push_back(d.atr); }
  auto era = [](int date) { int y = date / 10000; return y <= 2010 ? -1 : y <= 2018 ? 0 : y <= 2024 ? 1 : 2; };
  static Acc pool[NSIG][NN][NE], cell[NSIG][NN][NS][NE];
  for (size_t k = 41; k < D.size(); ++k) { const int e = era(D[k]); if (e < 0) continue;
    for (int h = 0; h < NS; ++h) { if (std::isnan(R[k][h])) continue;
      for (int ni = 0; ni < NN; ++ni) { const int N = NV[ni]; double m = 0, m2 = 0; int c = 0;
        for (int j = 1; j <= N; ++j) { const double v = R[k - j][h]; if (std::isnan(v)) continue; const double x = v / A[k - j]; m += x; m2 += x * x; c++; }
        if (c < N * 0.8) continue; m /= c; const double sd = std::sqrt(std::max(1e-12, m2 / c - m * m)), t = m / sd * std::sqrt(c);
        // drift: the slot's mean return (ATR units) over the previous 250 sessions, as points today
        double dr = 0; int dc = 0; for (int j = 1; j <= 250 && j <= (int)k; ++j) { const double v = R[k - j][h]; if (!std::isnan(v)) { dr += v / A[k - j]; dc++; } }
        const double drift = dc ? dr / dc * A[k] : 0; const int dir = m > 0 ? 1 : m < 0 ? -1 : 0; if (!dir) continue;
        for (int sg = 0; sg < NSIG; ++sg) { if (sg == 1 && std::fabs(t) < 1) continue;
          const double g = dir * R[k][h], net = g - cost, lv = g - live, ex = g - dir * drift;
          pool[sg][ni][e].add(net / A[k], ex / A[k], lv / A[k]); cell[sg][ni][h][e].add(net / A[k], ex / A[k], lv / A[k]); } } } }
  const char* EN[NE] = {"2011-18", "2019-24", "2025-26"}; const char* SG[NSIG] = {"S1 sign", "S2 |t|>=1"};
  printf("Same-half-hour periodicity (Heston-Korajczyk-Sadka) on %s, %zu sessions. Units: net per trade in %% of the day's ATR (cost %.1f pts at the day's price); "
         "ex = gross minus the slot's 250-day drift in the trade's direction; live = net at %.1f pts; t of net.\n", sym.c_str(), D.size(), cost, live);
  printf("\nPOOLED (all 13 slots, the claim):\n");
  for (int sg = 0; sg < NSIG; ++sg) for (int ni = 0; ni < NN; ++ni) { printf("  %-9s N=%-2d", SG[sg], NV[ni]); int ok = 0;
    for (int e = 0; e < NE; ++e) { const Acc& a = pool[sg][ni][e]; const double m = a.s / a.n * 100, x = a.ex / a.n * 100;
      printf(" | %s n %5.0f net %+6.3f ex %+6.3f live %+6.3f t %+5.1f", EN[e], a.n, m, x, a.live / a.n * 100, a.t()); ok += m > 0 && x > 0; }
    printf("%s\n", ok == NE ? "  << all eras net>0 & ex>0" : ""); }
  printf("\nPER SLOT (reading only; a cell needs t >= 3.3 in 2011-18):\n");
  for (int sg = 0; sg < NSIG; ++sg) for (int ni = 0; ni < NN; ++ni) { printf(" %s N=%d\n", SG[sg], NV[ni]);
    for (int h = 0; h < NS; ++h) { const int hm = 930 + 30 * h; printf("   %02d:%02d", (hm / 60 + 18) % 24, hm % 60);
      for (int e = 0; e < NE; ++e) { const Acc& a = cell[sg][ni][h][e]; printf(" | %s n %4.0f net %+6.3f ex %+6.3f t %+5.1f", EN[e], a.n, a.n ? a.s / a.n * 100 : 0, a.n ? a.ex / a.n * 100 : 0, a.t()); }
      printf("%s\n", cell[sg][ni][h][0].t() >= 3.3 ? "  << t>=3.3" : ""); } }
  return 0;
}
