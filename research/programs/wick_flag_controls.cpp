// wick_flag_controls.cpp — research/preregistered/2026-11-04_wick_flag_controls.md. Read-only.
// Direction / time / day controls (400 draws each), eras, cost stress and t for the bot's NY wick-flag trades
// (out/wick_flag_engine_trades.csv from wick_flag_parity.cpp). Exits for real and control trades are simulated the same way:
// from the entry bar, first touch with the stop checked first inside a bar, else the 15:54 bar's close.
// Build: g++ -O2 -std=c++20 research/programs/wick_flag_controls.cpp -o build-exp/wick_flag_controls ; run from the repo root.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <fstream>
#include <map>
#include <random>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>
struct Bar { long ep; double o, h, l, c; };
std::vector<Bar> B; std::unordered_map<long, int> IDX; std::map<int, std::pair<int, int>> DAY; std::map<int, double> ATR;
static int ymd(long ep) { time_t t = ep; struct tm g; gmtime_r(&t, &g); return (g.tm_year + 1900) * 10000 + (g.tm_mon + 1) * 100 + g.tm_mday; }
static int hm(long ep) { return (int)((ep % 86400) / 60); }
struct Res { double pts; bool stopped; };
static Res sim(int i0, int last, double e, int D, double R, double M) {
    const double st = e - D * R, tg = e + D * M;
    for (int i = i0; i <= last; ++i) {
        if (D > 0 ? B[i].l <= st : B[i].h >= st) return {-R, true};
        if (D > 0 ? B[i].h >= tg : B[i].l <= tg) return {M, false};
        if (hm(B[i].ep) >= 954) return {D * (B[i].c - e), false};
    }
    return {D * (B[last].c - e), false};
}
static bool ESM = false;   // 2026-11-04 MKT=ES: today ATR 57, cost 0.5 (+0.25 stop), 6 MES; extra cost steps of 0.25
static double usd(const Res& r, double atr, double extra) {
    if (ESM) return (r.pts * 57.0 / atr - 0.5 - 0.25 * extra - (r.stopped ? 0.25 : 0.0)) * 5.0 * 6.0;
    return (r.pts * 307.0 / atr - 1.36 - extra - (r.stopped ? 0.5 : 0.0)) * 2.0 * 3.0; }
struct T { int tf, date, dir, ib; double e, R, M; };
int main() {
    const char* mk = std::getenv("MKT"); const std::string MKT = mk && *mk ? mk : "NQ"; ESM = MKT != "NQ";
    { std::ifstream f("data/edge_lab/cache/" + MKT + ".csv"); std::string ln; Bar b; double v;
      while (std::getline(f, ln)) if (std::sscanf(ln.c_str(), "%ld,%lf,%lf,%lf,%lf,%lf", &b.ep, &b.o, &b.h, &b.l, &b.c, &v) == 6) { int m = hm(b.ep); if (m >= 570 && m < 960) { IDX[b.ep] = (int)B.size(); B.push_back(b); } } }
    for (int i = 0; i < (int)B.size(); ++i) { int d = ymd(B[i].ep); auto it = DAY.find(d); if (it == DAY.end()) DAY[d] = {i, i}; else it->second.second = i; }
    if (!ESM) { std::ifstream f("research/programs/inputs_20261019/nq_atr_edge_lab.csv"); std::string ln; while (std::getline(f, ln)) { int d; double a; if (std::sscanf(ln.c_str(), "%d,%lf", &d, &a) == 2) ATR[d] = a; } }
    else { std::vector<double> rg; for (auto& [d, p] : DAY) {   // prior-14-session RTH range (known at the open)
        if (rg.size() >= 14) { double a = 0; for (size_t j = rg.size() - 14; j < rg.size(); ++j) a += rg[j]; ATR[d] = a / 14; }
        double h = -1e18, l = 1e18; for (int i = p.first; i <= p.second; ++i) { h = std::max(h, B[i].h); l = std::min(l, B[i].l); } rg.push_back(h - l); } }
    std::vector<T> tr; { std::ifstream f(ESM ? "research/programs/out/wick_flag_engine_trades_" + MKT + ".csv" : std::string("research/programs/out/wick_flag_engine_trades.csv")); std::string ln; std::getline(f, ln);
      while (std::getline(f, ln)) { std::vector<std::string> c; std::stringstream ss(ln); std::string x; while (std::getline(ss, x, ',')) c.push_back(x);
        T t; t.tf = std::stoi(c[0]); t.date = std::stoi(c[1]); t.dir = std::stoi(c[4]); t.R = std::stod(c[6]); t.e = std::stod(c[8]); t.M = std::stod(c[9]);
        auto it = IDX.find(std::stol(c[10])); if (it == IDX.end() || !ATR.count(t.date) || !DAY.count(t.date)) continue; t.ib = it->second; tr.push_back(t); } }
    std::vector<int> days; for (auto& [d, p] : DAY) if (ATR.count(d)) days.push_back(d);
    std::mt19937_64 rng(20261104);
    auto report = [&](const char* name, std::vector<const T*> S) {
        if (S.size() < 30) return;
        std::vector<double> real; double sum = 0, sum1 = 0, sum2 = 0; std::map<int, double> yr; double era[3] = {0, 0, 0}; int en[3] = {0, 0, 0};
        for (auto* t : S) { const double a = ATR[t->date]; Res r = sim(t->ib, DAY[t->date].second, t->e, t->dir, t->R, t->M);
            double u = usd(r, a, 0); real.push_back(u); sum += u; sum1 += usd(r, a, 1); sum2 += usd(r, a, 2); yr[t->date / 10000] += u;
            int e = t->date < 20190101 ? 0 : t->date < 20250101 ? 1 : 2; era[e] += u; en[e]++; }
        const double n = S.size(), mean = sum / n; double var = 0; for (double x : real) var += (x - mean) * (x - mean); const double tt = mean / std::sqrt(var / (n - 1) / n);
        int dirb = 0, timb = 0, dayb = 0;
        for (int k = 0; k < 400; ++k) {
            double sd = 0, stt = 0, sdy = 0;
            for (auto* t : S) {
                const double a = ATR[t->date]; const auto [d0, d1] = DAY[t->date];
                const int D = (rng() & 1) ? t->dir : -t->dir; sd += usd(sim(t->ib, d1, t->e, D, t->R, t->M), a, 0);
                std::vector<int> cand; for (int i = t->ib; i <= std::min(d1, t->ib + 60); ++i) { if (hm(B[i].ep) < 925) cand.push_back(i); }   // T2' post-signal
                if (!cand.empty()) { int i = cand[rng() % cand.size()]; stt += usd(sim(i, d1, B[i].o, t->dir, t->R, t->M), a, 0); }
                const int d2 = days[rng() % days.size()]; const auto [e0, e1] = DAY[d2]; const double a2 = ATR[d2], s = a2 / a; const int m0 = hm(B[t->ib].ep);
                int j = -1; for (int i = e0; i <= e1; ++i) if (hm(B[i].ep) == m0) { j = i; break; }
                if (j >= 0) sdy += usd(sim(j, e1, B[j].o, t->dir, t->R * s, t->M * s), a2, 0); else sdy += 0;
            }
            dirb += sd / n < mean; timb += stt / n < mean; dayb += sdy / n < mean; if (k == 0) std::printf("   [draw 0 means: dir %+.2f time %+.2f day %+.2f vs real %+.2f]\n", sd / n, stt / n, sdy / n, mean);
        }
        int ypos = 0; for (auto& [y, v] : yr) ypos += v > 0;
        std::printf("%-10s n %5zu  net $%+6.2f/trade  t %+5.2f | dir %5.1f%%  post-time %5.1f%%  day %5.1f%% | eras 2010-18 %+6.2f (%d) 2019-24 %+6.2f (%d) 2025-26 %+6.2f (%d) | +1pt %+6.2f +2pt %+6.2f | years + %d/%zu\n",
                    name, S.size(), mean, tt, dirb / 4.0, timb / 4.0, dayb / 4.0, era[0] / std::max(1, en[0]), en[0], era[1] / std::max(1, en[1]), en[1], era[2] / std::max(1, en[2]), en[2],
                    sum1 / n, sum2 / n, ypos, yr.size());
        std::fflush(stdout);
    };
    std::vector<const T*> all; for (auto& t : tr) all.push_back(&t);
    report("all 1-5m", all);
    for (int tf = 1; tf <= 5; ++tf) { std::vector<const T*> s; for (auto& t : tr) if (t.tf == tf) s.push_back(&t); char nm[16]; std::snprintf(nm, 16, "%dm", tf); report(nm, s); }
    { std::vector<const T*> s; for (auto& t : tr) if (t.tf >= 2) s.push_back(&t); report("2-5m", s); }
}
