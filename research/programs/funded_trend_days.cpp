// 2026-11-04 funded_trend_days.cpp (founder: "if we have a funded account, only trade it on days where we are trending, and trade it
// with strategies that would generate us the most"; research/preregistered/2026-11-04_funded_trend_days.md). Read-only on
// data/edge_lab/cache. Writes three files for funded_trend_days.py (the filters + funded account live there):
//  <out>/ftd_days.csv   date, atr, the walk-forward trend-day model (vol_trend_model.cpp's M2 ported unchanged) at 10:30 (p1030, cut1030)
//                       and the same model on the 09:30 inputs only (p0930, cut0930) — cut = earlier years' top-third threshold
//  <out>/ftd_bars.f32   float32 [days][390][3]: per RTH minute k (tday_min 930 + k) the close, the high and the low SINCE 09:30
//                       (missing minutes carry the last value; NaN before the first bar); open = ftd_days.csv o930
//  <out>/ftd_trades.csv trend_day_strats.cpp's trend-day entries on EVERY day (no strong-day condition — the filter supplies it):
//                       T1 10:30, T5 breakout of the 10:30 extreme, T6 13:00, T7 10:00 (stop 0.15 ATR, hold to 15:55), and the first
//                       flag-mid flag of the day (inputs_20261021/flagmid_trades.csv, converted back to raw points). Columns as the
//                       readiness wf_trades files: date, strat, entry_epoch, dir, gross_pts, mae (≤ 0), mfe, stop_pts, atr — RAW points.
// tday_min = minutes since 18:00 ET: 09:30 = 930, 10:30 = 990, 15:55 = 1315. Epochs are New York wall clock written as UTC.
// Usage: funded_trend_days <out dir>
#include "paper/payout_sim.hpp"
#include "research/meta.hpp"
#include <cstdio>
#include <fstream>
#include <numeric>
using namespace lab;
struct Lin { std::vector<double> mu, sd, w; double b = 0; };
static Lin fit(const std::vector<std::vector<double>>& X, const std::vector<double>& y, bool logistic, double lam) {
  const size_t n = X.size(), p = X[0].size(); Lin m; m.mu.assign(p, 0); m.sd.assign(p, 0); m.w.assign(p, 0);
  for (auto& x : X) for (size_t j = 0; j < p; ++j) m.mu[j] += x[j] / n;
  for (auto& x : X) for (size_t j = 0; j < p; ++j) m.sd[j] += (x[j] - m.mu[j]) * (x[j] - m.mu[j]) / n;
  for (auto& s : m.sd) s = s > 1e-12 ? std::sqrt(s) : 1;
  double ym = std::accumulate(y.begin(), y.end(), 0.0) / n; m.b = logistic ? std::log(std::clamp(ym, 0.01, 0.99) / (1 - std::clamp(ym, 0.01, 0.99))) : ym;
  for (int it = 0; it < 3000; ++it) { std::vector<double> g(p, 0); double gb = 0;
    for (size_t i = 0; i < n; ++i) { double z = m.b; for (size_t j = 0; j < p; ++j) z += m.w[j] * (X[i][j] - m.mu[j]) / m.sd[j];
      const double pr = logistic ? 1 / (1 + std::exp(-z)) : z, e = pr - y[i]; gb += e / n; for (size_t j = 0; j < p; ++j) g[j] += e * (X[i][j] - m.mu[j]) / m.sd[j] / n; }
    for (size_t j = 0; j < p; ++j) m.w[j] -= 0.1 * (g[j] + lam * m.w[j] / n); m.b -= 0.1 * gb; }
  return m; }
static double pred(const Lin& m, const std::vector<double>& x) { double z = m.b; for (size_t j = 0; j < x.size(); ++j) z += m.w[j] * (x[j] - m.mu[j]) / m.sd[j]; return 1 / (1 + std::exp(-z)); }
static double auc(const std::vector<double>& p, const std::vector<double>& y) { std::vector<size_t> o(p.size()); std::iota(o.begin(), o.end(), 0);
  std::sort(o.begin(), o.end(), [&](size_t a, size_t b) { return p[a] < p[b]; }); double r = 0, np = 0, nn = 0; for (size_t k = 0; k < o.size(); ++k) { if (y[o[k]] > 0.5) { r += k + 1; np++; } else nn++; }
  return (r - np * (np + 1) / 2) / std::max(1.0, np * nn); }

int main(int argc, char** argv) {
  if (argc < 2) { fprintf(stderr, "usage: funded_trend_days <out dir>\n"); return 2; }
  const std::string out = argv[1];
  std::set<int> fomc; paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  { std::ifstream ff("data/edge_lab/cache/fomc.txt"); std::string line; while (std::getline(ff, line)) { int y, m, dd; if (std::sscanf(line.c_str(), "%d-%d-%d", &y, &m, &dd) == 3) fomc.insert(y * 10000 + m * 100 + dd); } }
  if (!load_raw("data/edge_lab/cache", "NQ", s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix); load_events("data/edge_lab/cache", s);

  // ── 1. the trend-day model, exactly vol_trend_model.cpp's M2 (x1 at 10:30) + the same on x0 only (09:30) ──
  struct M { int date, year; double trend; std::vector<double> x0, x1; double p1 = NAN, c1 = NAN, p0 = NAN, c0 = NAN; };
  std::vector<M> V; const Day* p1 = nullptr; const Day* p2 = nullptr; const Day* p3 = nullptr; std::vector<double> v1h;
  for (auto& d : s.days) { if (!d.ok) continue;
    double onh = -1e18, onl = 1e18, e = NAN, x = NAN, h1 = -1e18, l1 = 1e18, c1 = NAN, vol1 = 0;
    for (int i = d.b0; i < d.b1; ++i) { const int tm = tday_min(s.t[i]); if (tm < 930) { onh = std::max(onh, (double)s.h[i]); onl = std::min(onl, (double)s.l[i]); continue; }
      if (std::isnan(e)) e = s.o[i]; if (tm >= 1315) { x = s.o[i]; break; }
      if (tm < 990) { h1 = std::max(h1, (double)s.h[i]); l1 = std::min(l1, (double)s.l[i]); c1 = s.c[i]; vol1 += s.v[i]; } }
    const bool okRow = p1 && p2 && p3 && !d.rollwin && d.atr > 0 && !std::isnan(d.vix) && !std::isnan(e) && !std::isnan(x) && !std::isnan(c1) && d.date >= 20100901 && onh > onl;
    if (okRow) { const double dir = c1 > e ? 1 : -1; double vavg = 0; for (double v : v1h) vavg += v; vavg = v1h.empty() ? vol1 : vavg / v1h.size();
      const double A = d.atr, ibs = p1->rh > p1->rl ? (p1->rc - p1->rl) / (p1->rh - p1->rl) : 0.5, gap = (e - d.pc) / A;
      M z; z.date = d.date; z.year = d.date / 10000; z.trend = ((d.rc - d.ro) * dir > 0 && std::fabs(d.rc - d.ro) >= 0.5 * (d.rh - d.rl)) ? 1 : 0;
      auto nz = [](double v) { return std::isnan(v) ? 0.0 : v; };
      z.x0 = {gap, std::fabs(gap), (p1->rh - p1->rl) / A, (onh - onl) / A, std::log(d.vix), nz(d.vixc1), nz(d.vixc5), ibs, nz(d.rsi2) / 100, nz(d.e5), nz(d.r5), nz(d.e10), nz(d.r10), (double)d.fomc, (double)d.cpi, (double)d.nfp, (double)d.opex};
      z.x1 = z.x0; const double r1 = std::max(h1 - l1, 0.25); z.x1.insert(z.x1.end(), {(c1 - e) / A * dir, r1 / A, std::fabs(c1 - e) / r1, std::log(std::max(vol1, 1.0) / std::max(vavg, 1.0))});
      V.push_back(std::move(z)); }
    v1h.push_back(vol1); if (v1h.size() > 20) v1h.erase(v1h.begin());
    p3 = p2; p2 = p1; p1 = &d; }
  for (int Y = 2012; Y <= 2026; ++Y) { std::vector<std::vector<double>> X0, X1; std::vector<double> yT;
    for (auto& z : V) if (z.year < Y) { X0.push_back(z.x0); X1.push_back(z.x1); yT.push_back(z.trend); }
    if (X0.size() < 200) continue;
    const Lin m1 = fit(X1, yT, true, 1.0), m0 = fit(X0, yT, true, 1.0);
    std::vector<double> t1, t0; for (auto& z : V) if (z.year < Y) { t1.push_back(pred(m1, z.x1)); t0.push_back(pred(m0, z.x0)); }
    std::sort(t1.begin(), t1.end()); std::sort(t0.begin(), t0.end());
    for (auto& z : V) if (z.year == Y) { z.p1 = pred(m1, z.x1); z.c1 = t1[t1.size() * 2 / 3]; z.p0 = pred(m0, z.x0); z.c0 = t0[t0.size() * 2 / 3]; } }
  { std::vector<double> a, b, y; for (auto& z : V) if (!std::isnan(z.p1)) { a.push_back(z.p1); b.push_back(z.p0); y.push_back(z.trend); }
    fprintf(stderr, "trend-day model, walk-forward 2012-26 (%zu days): AUC 10:30 %.3f · AUC 09:30 %.3f\n", y.size(), auc(a, y), auc(b, y)); }
  std::map<int, const M*> mi; for (auto& z : V) mi[z.date] = &z;

  // ── 2. day state + bars ──
  struct DB { int date; double atr; bool roll; std::vector<double> O, H, L, C, V; std::vector<int> TM; int64_t t0; };
  std::vector<DB> days;
  for (auto& d : s.days) { if (!d.ok || !(d.atr > 0)) continue; DB z{d.date, d.atr, d.rollwin, {}, {}, {}, {}, {}, {}, 0};
    for (int i = d.b0; i < d.b1; ++i) { const int tm = tday_min(s.t[i]); if (tm < 930 || tm >= 1320) continue; if (z.O.empty()) z.t0 = s.t[i] - (tm - 930) * 60;
      z.O.push_back(s.o[i]); z.H.push_back(s.h[i]); z.L.push_back(s.l[i]); z.C.push_back(s.c[i]); z.V.push_back(s.v[i]); z.TM.push_back(tm); }
    if (z.O.size() >= 300) days.push_back(std::move(z)); }
  { FILE* f = std::fopen((out + "/ftd_days.csv").c_str(), "w"); FILE* b = std::fopen((out + "/ftd_bars.f32").c_str(), "wb");
    if (!f || !b) { fprintf(stderr, "cannot write to %s\n", out.c_str()); return 1; }
    fprintf(f, "date,atr,o930,roll,p1030,cut1030,p0930,cut0930,trend\n");
    std::vector<float> buf(390 * 3);
    for (auto& z : days) { auto it = mi.find(z.date); const M* m = it == mi.end() ? nullptr : it->second;
      fprintf(f, "%d,%.4f,%.4f,%d,%.5f,%.5f,%.5f,%.5f,%d\n", z.date, z.atr, z.O[0], (int)z.roll, m ? m->p1 : NAN, m ? m->c1 : NAN, m ? m->p0 : NAN, m ? m->c0 : NAN, m ? (int)m->trend : -1);
      double c = NAN, hi = -1e18, lo = 1e18; size_t j = 0;
      for (int k = 0; k < 390; ++k) { while (j < z.TM.size() && z.TM[j] == 930 + k) { hi = std::max(hi, z.H[j]); lo = std::min(lo, z.L[j]); c = z.C[j]; ++j; }
        buf[k * 3] = (float)c; buf[k * 3 + 1] = std::isnan(c) ? NAN : (float)hi; buf[k * 3 + 2] = std::isnan(c) ? NAN : (float)lo; }
      std::fwrite(buf.data(), sizeof(float), buf.size(), b); }
    std::fclose(f); std::fclose(b); }

  // ── 3. trend-day entries on every day (trend_day_strats.cpp's T1 / T5 / T6 / T7, unscaled) + first flag-mid flag ──
  FILE* ft = std::fopen((out + "/ftd_trades.csv").c_str(), "w"); fprintf(ft, "date,strat,entry_epoch,dir,gross_pts,mae,mfe,stop_pts,atr\n");
  auto run = [&](const DB& z, size_t k, double e, int dir, double st, bool fillK, double& mae, double& mfe) -> double {
    const double stop = e - dir * st; mae = mfe = 0;
    if (fillK) { const double adv = dir > 0 ? e - z.L[k] : z.H[k] - e; if (adv >= st) { mae = st; return -st; } mae = std::max(0.0, adv); }
    for (size_t j = k + 1; j < z.C.size(); ++j) { if (z.TM[j] >= 1315) return dir * (z.O[j] - e);
      if (dir * ((dir > 0 ? z.L[j] : z.H[j]) - stop) <= 0) { mae = std::max(mae, st); return -st; }
      mae = std::max(mae, dir > 0 ? e - z.L[j] : z.H[j] - e); mfe = std::max(mfe, dir > 0 ? z.H[j] - e : e - z.L[j]); }
    return dir * (z.C.back() - e); };
  int nT[5] = {0};
  for (auto& z : days) { if (z.roll || z.date > 20261016 || z.O.size() < 370) continue; const double A = z.atr;
    auto emit = [&](const char* nm, int si, size_t k, double e, int dir, bool fillK) { double mae, mfe; const double g = run(z, k, e, dir, 0.15 * A, fillK, mae, mfe);
      const int64_t ep = z.t0 + (int64_t)(z.TM[k] - 930) * 60 + (fillK ? 30 : 60);
      fprintf(ft, "%d,%s,%lld,%d,%.4f,%.4f,%.4f,%.4f,%.4f\n", z.date, nm, (long long)ep, dir, g, -mae, mfe, 0.15 * A, A); nT[si]++; };
    auto at = [&](int tm, size_t& ke, int& dir) { size_t k = 0; while (k < z.C.size() && z.TM[k] < tm) ++k; if (k == 0 || k >= z.C.size()) return false; ke = k - 1; const double mv = z.C[ke] - z.O[0]; if (mv == 0) return false; dir = mv > 0 ? 1 : -1; return true; };
    size_t k; int dir;
    if (at(990, k, dir)) { emit("T1", 0, k, z.C[k], dir, false);
      double ex = dir > 0 ? -1e18 : 1e18; for (size_t j = 0; j <= k; ++j) ex = dir > 0 ? std::max(ex, z.H[j]) : std::min(ex, z.L[j]); const double lev = ex + dir * 0.25;
      for (size_t j = k + 1; j < z.C.size() && z.TM[j] < 1200; ++j) if (dir * ((dir > 0 ? z.H[j] : z.L[j]) - lev) >= 0) { const double e = dir > 0 ? std::max(z.O[j], lev) : std::min(z.O[j], lev); emit("T5", 1, j, e, dir, true); break; } }
    if (at(1140, k, dir)) emit("T6", 2, k, z.C[k], dir, false);
    if (at(960, k, dir)) emit("T7", 3, k, z.C[k], dir, false); }
  { double Anow = 0; for (auto& z : days) if (z.date <= 20261016) Anow = z.atr; std::map<int, const DB*> ci; for (auto& z : days) ci[z.date] = &z;
    std::ifstream f("research/programs/inputs_20261021/flagmid_trades.csv"); std::string line; std::getline(f, line); int last = -1;
    while (std::getline(f, line)) { int date, top, k; double g, mae, mfe; if (sscanf(line.c_str(), "%d,%d,%lf,%lf,%lf,%d", &date, &top, &g, &mae, &mfe, &k) != 6) continue;
      if (date == last) continue; auto it = ci.find(date); if (it == ci.end() || k < 0) continue; last = date; const DB& z = *it->second; const double r = z.atr / Anow;
      const double gr = g * r, mr = mae * r; const bool stopped = g < 0 && std::fabs(g + mae) < 0.01;
      fprintf(ft, "%d,flag,%lld,1,%.4f,%.4f,%.4f,%.4f,%.4f\n", date, (long long)(z.t0 + (int64_t)k * 60 + 60), gr, -mr, mfe * r, stopped ? mr : 0.0, z.atr); nT[4]++; } }
  std::fclose(ft);
  fprintf(stderr, "days %zu · trades T1 %d T5 %d T6 %d T7 %d flag %d\n", days.size(), nT[0], nT[1], nT[2], nT[3], nT[4]);
  return 0;
}
