// 2026-11-01 pair_cost_sizing.cpp (founder: "test all" — the two levers left for one 25K after the second-edge searches failed).
// Inputs: walk-forward trades of the 10:00 pair at 1R (pdm_mom_hw, pdm_gap_hw) and the 10:00 scalp (scalp_m1_1000), edge_lab
// --trades on the full history (research/programs/inputs_20261101/*.csv), and the NQ 1m cache for the entry bar + features.
// Everything below is fixed before the run.
//  A  LIMIT ENTRY  instead of market at the decision bar's open: a limit 1 tick better, valid for that minute; filled only if the
//     bar trades 1 tick THROUGH it (long: low <= open - 0.50). Filled trades keep their gross (brackets ride the fill) and pay the
//     limit round trip (2.0 or 2.5 pts: commission + exit slippage, no entry slippage); unfilled = no trade. Market = 3.5 pts.
//     Reported: fill rate, gross of filled vs missed trades (adverse selection), net per trade and per session.
//  B  REGIME SIZING  known at entry: VIX (prior close), ATR percentile vs the last 250 sessions, |gap| / ATR, path efficiency at
//     the decision (|px - 09:30 open| / 09:30-to-decision range), both pair sides agree, weekday. Walk-forward by year: buckets =
//     terciles of the PRIOR years' values; weight = clip(bucket mean R / overall mean R, 0, 2) from prior years only (>= 2 years);
//     the OOS score is the weighted mean R per unit of average size vs the flat mean R, 2013-2026, at the 3.5-pt cost.
// Usage: pair_cost_sizing (from the repo root). Read-only.
#include "research/meta.hpp"
#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
using namespace lab;
struct T { int date; int64_t ep; int dir; double gross, stop, atr; long bar; };
static std::vector<T> load(const std::string& p) {
  std::vector<T> v; std::ifstream f(p); std::string l; std::getline(f, l);
  while (std::getline(f, l)) { std::stringstream ss(l); std::vector<std::string> x; std::string s; while (std::getline(ss, s, ',')) x.push_back(s);
    if (x.size() < 11) continue; v.push_back({std::stoi(x[0]), std::stoll(x[1]), std::stoi(x[3]), std::stod(x[4]), std::stod(x[9]), std::stod(x[10]), -1}); }
  return v; }
int main() {
  std::set<int> fomc; paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw("data/edge_lab/cache", "NQ", s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix);
  std::map<int64_t, long> at; for (size_t i = 0; i < s.size(); ++i) at[s.t[i]] = (long)i;
  std::map<int, int> dayidx; for (size_t d = 0; d < s.days.size(); ++d) dayidx[s.days[d].date] = (int)d;
  const std::string dir = "research/programs/inputs_20261101/";
  auto mom = load(dir + "pdm_mom_hw.csv"), gap = load(dir + "pdm_gap_hw.csv"), scalp = load(dir + "scalp_m1_1000.csv");
  std::set<int> mdays, gdays; for (auto& t : mom) mdays.insert(t.date); for (auto& t : gap) gdays.insert(t.date);
  // the pair as one trade a day (the gap side first; both sides fire the same bar in the same direction)
  std::map<int, T> pm; for (auto& t : mom) pm[t.date] = t; for (auto& t : gap) pm[t.date] = t;
  std::vector<T> pair; for (auto& [d, t] : pm) pair.push_back(t);
  const int nsess = (int)std::count_if(s.days.begin(), s.days.end(), [](const Day& d) { return d.ok && d.date >= 20110701; });
  auto run = [&](const char* name, std::vector<T> v) {
    for (auto& t : v) { auto it = at.find(t.ep); t.bar = it == at.end() ? -1 : it->second; }
    // ---- A: limit entry
    int n = 0, filled = 0; double gF = 0, gM = 0, net_mkt = 0, net_l20 = 0, net_l25 = 0; int nF = 0, nM = 0, wF = 0, wAll = 0;
    for (auto& t : v) { if (t.bar < 0 || t.date < 20110701) continue; ++n;
      const double o = s.o[t.bar], lim = o - t.dir * 0.25;
      const bool fill = t.dir > 0 ? s.l[t.bar] <= lim - 0.25 : s.h[t.bar] >= lim + 0.25;
      net_mkt += t.gross - 3.5; wAll += t.gross - 3.5 > 0;
      if (fill) { ++filled; gF += t.gross; ++nF; net_l20 += t.gross - 2.0; net_l25 += t.gross - 2.5; wF += t.gross - 2.0 > 0; } else { gM += t.gross; ++nM; } }
    printf("\n=== %s — %d trades 2011-07 → (%d sessions)\n", name, n, nsess);
    printf("A LIMIT ENTRY (1 tick better, this minute, needs a trade-through): filled %d (%.0f %%)\n", filled, 100.0 * filled / n);
    printf("  gross pts/trade: filled %+.2f | missed %+.2f  (missed − filled = what the limit gives up per missed trade)\n", nF ? gF / nF : 0, nM ? gM / nM : 0);
    printf("  market (3.5): %+.2f pts/trade, %+.2f pts/session, win %.0f %% | limit (2.0): %+.2f pts/fill, %+.2f pts/session, win %.0f %% | limit (2.5): %+.2f pts/session\n",
           net_mkt / n, net_mkt / nsess, 100.0 * wAll / n, nF ? net_l20 / nF : 0, net_l20 / nsess, nF ? 100.0 * wF / nF : 0, net_l25 / nsess);
    // ---- B: regime sizing, walk-forward by year
    struct F { const char* name; std::function<double(const T&)> f; };
    auto eff = [&](const T& t) -> double { if (t.bar < 0) return (double)NAN; const Day& d = s.days[s.day_of[t.bar]]; if (d.rth0 < 0) return (double)NAN;
      double hi = -1e18, lo = 1e18; for (long i = d.rth0; i < t.bar; ++i) { hi = std::max(hi, (double)s.h[i]); lo = std::min(lo, (double)s.l[i]); }
      return hi > lo ? std::fabs(s.o[t.bar] - s.o[d.rth0]) / (hi - lo) : (double)NAN; };
    auto dayof = [&](const T& t) -> const Day* { auto it = dayidx.find(t.date); return it == dayidx.end() ? nullptr : &s.days[it->second]; };
    std::vector<F> feats = {
      {"VIX (prior close)", [&](const T& t) { auto d = dayof(t); return d ? d->vix : (double)NAN; }},
      {"ATR vs its 250-day pct", [&](const T& t) -> double { auto d = dayof(t); if (!d) return (double)NAN; int k = (int)(d - &s.days[0]), c = 0, b = 0;
          for (int j = std::max(0, k - 250); j < k; ++j) if (s.days[j].atr > 0) { ++c; b += s.days[j].atr < d->atr; } return c > 50 ? (double)b / c : (double)NAN; }},
      {"|gap| / ATR", [&](const T& t) { auto d = dayof(t); return d && d->atr > 0 && !std::isnan(d->pc) ? std::fabs(d->ro - d->pc) / d->atr : (double)NAN; }},
      {"path efficiency at entry", eff},
      {"both pair sides agree", [&](const T& t) { return (double)(mdays.count(t.date) && gdays.count(t.date)); }},
      {"weekday", [&](const T& t) { auto d = dayof(t); return d ? (double)d->dow : (double)NAN; }},
      {"yesterday's IBS", [&](const T& t) { auto d = dayof(t); return d ? d->pibs : (double)NAN; }},
    };
    printf("B REGIME SIZING (walk-forward by year; weight = clip(bucket mean R / mean R, 0, 2) from earlier years; cost 3.5)\n");
    auto Rof = [](const T& t) { return t.stop > 0 ? (t.gross - 3.5) / t.stop : (t.gross - 3.5) / (0.5 * t.atr); };
    for (auto& fe : feats) {
      double sw = 0, swr = 0, sr = 0; int m = 0; std::map<int, std::pair<double, double>> by;   // year → (flat, weighted/avgw)
      for (int Y = 2013; Y <= 2026; ++Y) {
        std::vector<std::pair<double, double>> past, cur;   // (feature, R)
        for (auto& t : v) { const double x = fe.f(t); if (std::isnan(x)) continue; const int y = t.date / 10000;
          if (y < Y) past.push_back({x, Rof(t)}); else if (y == Y) cur.push_back({x, Rof(t)}); }
        if (past.size() < 60 || cur.empty()) continue;
        std::vector<double> xs; for (auto& p : past) xs.push_back(p.first); std::sort(xs.begin(), xs.end());
        const bool binary = xs.front() == 0 && xs.back() == 1 && std::all_of(xs.begin(), xs.end(), [](double z) { return z == 0 || z == 1; });
        const bool wk = std::string(fe.name) == "weekday";
        auto bucket = [&](double x) { if (binary) return (int)x; if (wk) return (int)x;
          const double q1 = xs[xs.size() / 3], q2 = xs[2 * xs.size() / 3]; return x < q1 ? 0 : x < q2 ? 1 : 2; };
        std::map<int, std::pair<double, int>> bm; double all = 0; for (auto& p : past) { auto& b = bm[bucket(p.first)]; b.first += p.second; ++b.second; all += p.second; }
        all /= past.size();
        double yw = 0, ywr = 0, yr = 0;
        for (auto& c : cur) { auto it = bm.find(bucket(c.first)); double w = 1;
          if (all > 0 && it != bm.end() && it->second.second >= 15) w = std::clamp(it->second.first / it->second.second / all, 0.0, 2.0);
          sw += w; swr += w * c.second; sr += c.second; ++m; yw += w; ywr += w * c.second; yr += c.second; }
        by[Y] = {yr / cur.size(), yw > 0 ? ywr / yw : 0};
      }
      int better = 0; for (auto& [y, p] : by) better += p.second > p.first;
      printf("  %-26s OOS %d trades: flat %+.3f R | sized %+.3f R per unit of average size (avg size %.2f) | better in %d/%zu years\n",
             fe.name, m, m ? sr / m : 0, sw > 0 ? swr / sw : 0, m ? sw / m : 0, better, by.size());
    }
  };
  run("10:00 PAIR 1R (one trade a day)", pair);
  run("10:00 SCALP (scalp_m1_1000)", scalp);
  return 0;
}
