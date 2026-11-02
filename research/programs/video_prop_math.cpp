// video_prop_math.cpp — 2026-10-31: the claims of "How to Beat Prop Firms" (ImanTrading) on real NQ 1-min paths
// (research/preregistered/2026-10-31_video_prop_math.md). Zero-edge = random direction; cost $3 per MNQ round trip.
// Read-only: data/edge_lab/cache/NQ.csv + releases.csv. Output: stdout (saved to research/programs/out/video_prop_math.txt).
#include "paper/payout_sim.hpp"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <fstream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>

static const int S0 = 480, NS = 480;          // slots = minutes from 08:00 ET, 480 of them (08:00 … 15:59)
static const int FLAT = 15 * 60 + 55 - S0;    // 15:55
static const double MNQ = 2.0; static double COST = 3.0;    // $/pt per MNQ, $ round trip per MNQ

struct Day { int ymd; float o[NS], h[NS], l[NS], c[NS]; double atr = 0; bool cpi = false, nfp = false; };
static std::vector<Day> D;

static uint64_t sm(uint64_t& s) { uint64_t z = (s += 0x9E3779B97F4A7C15ULL); z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; return z ^ (z >> 31); }
static int rdir(uint64_t& s) { return (sm(s) & 1) ? 1 : -1; }

static void load() {
  std::ifstream in("data/edge_lab/cache/NQ.csv"); std::string ln;
  std::map<long, size_t> idx;
  while (std::getline(in, ln)) {
    long e; double o, h, l, c; if (sscanf(ln.c_str(), "%ld,%lf,%lf,%lf,%lf", &e, &o, &h, &l, &c) != 5) continue;
    long dn = e / 86400; int tod = (int)(e % 86400) / 60; if (tod < S0 || tod >= S0 + NS) continue;
    auto it = idx.find(dn);
    if (it == idx.end()) { time_t t = dn * 86400; tm g; gmtime_r(&t, &g); Day d; d.ymd = (g.tm_year + 1900) * 10000 + (g.tm_mon + 1) * 100 + g.tm_mday;
      std::fill(d.o, d.o + NS, NAN); std::fill(d.h, d.h + NS, NAN); std::fill(d.l, d.l + NS, NAN); std::fill(d.c, d.c + NS, NAN);
      D.push_back(d); it = idx.emplace(dn, D.size() - 1).first; }
    Day& d = D[it->second]; int s = tod - S0; d.o[s] = o; d.h[s] = h; d.l[s] = l; d.c[s] = c;
  }
  std::vector<Day> K; std::vector<double> rng;
  for (auto& d : D) {
    int n = 0; double hi = -1e18, lo = 1e18; for (int s = 90; s < NS; ++s) if (!std::isnan(d.o[s])) { ++n; hi = std::max<double>(hi, d.h[s]); lo = std::min<double>(lo, d.l[s]); }
    if (n < 350 || std::isnan(d.o[90])) continue;
    if (rng.size() >= 14) { double a = 0; for (size_t k = rng.size() - 14; k < rng.size(); ++k) a += rng[k]; d.atr = a / 14; K.push_back(d); }
    rng.push_back(hi - lo);
  }
  D.swap(K);
  std::ifstream r("data/edge_lab/cache/releases.csv"); std::map<int, std::string> rel;
  while (std::getline(r, ln)) { int y; char k[16]; if (sscanf(ln.c_str(), "%d,%15s", &y, k) == 2) rel[y] += k; }
  for (auto& d : D) { auto it = rel.find(d.ymd); if (it != rel.end()) { d.cpi = it->second.find("cpi") != std::string::npos; d.nfp = it->second.find("nfp") != std::string::npos; } }
}

// Trailing state of an account (floor follows the peak, locked at `lock`).
struct Acct { double bal, floor, peak, dd, lock; int mode; };   // mode 0 static, 1 EOD trail, 2 intraday trail
static void trail(Acct& a, double eq) { if (a.mode == 0) return; a.peak = std::max(a.peak, eq); a.floor = std::max(a.floor, std::min(a.peak - a.dd, a.lock)); }

struct TR { bool ok = false; double pnl = 0, mae = 0, mfe = 0; int exit = 0; bool breach = false; };
// One bracket trade of q MNQ from slot `s` (entry = that bar's open). `base` = account equity before the trade.
// Breach = equity touches the floor (adverse extreme of a bar, or a gap fill); in intraday mode the floor moves with open profit.
static TR walk(const Day& d, int s, int dir, int q, double stop_pts, double tgt_pts, Acct* a, double base, int last = FLAT, bool fav_first = false) {
  TR r; while (s < last && std::isnan(d.o[s])) ++s; if (s >= last) return r;
  r.ok = true; const double E = d.o[s], cost = COST * q, k = MNQ * q;
  const double SP = E - dir * stop_pts, TP = tgt_pts > 0 ? E + dir * tgt_pts : NAN;
  auto eqp = [&](double px) { return base + dir * (px - E) * k - cost; };
  for (int i = s; i <= last; ++i) {
    if (std::isnan(d.o[i])) continue;
    if (i == last) { r.pnl = eqp(d.o[i]) - base; r.exit = i; break; }
    const double op = d.o[i];
    if (i > s) {
      if (dir * (op - SP) <= 0) { r.pnl = eqp(op) - base; r.mae = std::min(r.mae, r.pnl); r.exit = i; if (a && base + r.pnl <= a->floor) r.breach = true; return r; }
      if (!std::isnan(TP) && dir * (op - TP) >= 0) { r.pnl = eqp(op) - base; r.mfe = std::max(r.mfe, r.pnl); r.exit = i; if (a && a->mode == 2) trail(*a, base + r.pnl); return r; }
    }
    const double fav = dir > 0 ? d.h[i] : d.l[i], adv = dir > 0 ? d.l[i] : d.h[i];
    const bool hitS = dir * (adv - SP) <= 0, hitT = !std::isnan(TP) && dir * (fav - TP) >= 0;
    auto do_fav = [&]() { double px = hitT ? TP : fav; double e = eqp(px); r.mfe = std::max(r.mfe, e - base); if (a && a->mode == 2) trail(*a, e + cost); };
    auto do_adv = [&]() { double px = hitS ? SP : adv; double e = eqp(px); r.mae = std::min(r.mae, e - base); if (a && e <= a->floor) r.breach = true; };
    if (fav_first) { do_fav(); if (hitT) { r.pnl = eqp(TP) - base; r.exit = i; return r; } do_adv(); }
    else { if (a && a->mode == 2) do_fav(); do_adv(); }
    if (r.breach) { r.pnl = hitS ? eqp(SP) - base : r.mae; r.exit = i; return r; }
    if (hitS) { r.pnl = eqp(SP) - base; r.exit = i; return r; }
    if (!fav_first) { do_fav(); if (hitT) { r.pnl = eqp(TP) - base; r.exit = i; return r; } }
  }
  return r;
}

// Size a dollar bracket: q MNQ with stop at ~0.25 ATR (k_atr), capped; returns false when it cannot be placed.
static bool size_it(const Day& d, double risk, double tgt, int cap, double k_atr, int& q, double& sp, double& tp) {
  q = (int)std::floor(risk / (k_atr * d.atr * MNQ)); q = std::max(1, std::min(cap, q));
  while (q > 1 && risk - COST * q < 0.05 * risk) --q;
  sp = (risk - COST * q) / (MNQ * q); tp = tgt > 0 ? (tgt + COST * q) / (MNQ * q) : 0;
  return sp > 0.25;
}

struct Pol {                       // eval policy
  int kind = 0;                    // 0 max aggression (risk = room), 1 fixed risk
  double risk = 0, rr = 1.5, perday = 0;   // perday = cap on a day's target ($), 0 = none
  std::vector<int> slots{90};      // entry slots (minutes from 08:00); 90 = 09:30
  double dll = 0, up_after = 0, up_mult = 1; bool house = false, mart = false; double k_atr = 0.25;
};
struct Plan { double start, dd, target, cons; int mindays, cap, mode; double lock_off = 100; };
struct EvalR { bool pass = false; int days = 0; double bal = 0; int idx = 0; };

static EvalR run_eval(const Plan& P, const Pol& pol, int s0, uint64_t seed, double start_bal = -1, int horizon = 300) {
  Acct a{start_bal > 0 ? start_bal : P.start, P.start - P.dd, P.start, P.dd, P.start + P.lock_off, P.mode};
  a.peak = std::max(P.start, a.bal);
  EvalR o; double best = 0; int days = 0, losses = 0;
  for (int k = 0; k < horizon && s0 + k < (int)D.size(); ++k) {
    const Day& d = D[s0 + k]; double dp = 0; int traded = 0; int next = 0;
    for (int si = 0; si < (int)pol.slots.size(); ++si) {
      int slot = std::max(pol.slots[si], next); if (slot >= FLAT - 5) break;
      const double room = a.bal + dp - a.floor; const double needed = P.target - (a.bal + dp - P.start);
      if (needed <= 0) break;
      double risk, tgt;
      if (pol.kind == 0) { risk = std::min(room, P.dd); tgt = needed; if (pol.perday > 0) tgt = std::min(tgt, pol.perday - dp); }
      else {
        risk = pol.risk; if (pol.mart) risk = pol.risk * std::pow(2.0, losses);
        if (pol.up_after > 0 && dp >= pol.up_after) risk *= pol.up_mult;
        if (pol.house && dp > 0) risk = pol.risk + dp;
        risk = std::min(risk, room);
        if (pol.dll > 0) risk = std::min(risk, pol.dll + dp);
        tgt = pol.rr * risk; if (pol.perday > 0) tgt = std::min(tgt, pol.perday - dp);
        tgt = std::min(tgt, std::max(needed, 50.0));
      }
      if (risk < 40 || tgt < 30) break;
      int q; double sp, tp; if (!size_it(d, risk, tgt, P.cap, pol.k_atr, q, sp, tp)) break;
      TR t = walk(d, slot, rdir(seed), q, sp, tp, &a, a.bal + dp);
      if (!t.ok) break;
      ++traded; dp += t.pnl; next = t.exit + 1;
      if (t.breach || a.bal + dp <= a.floor) { o.days = days + 1; o.bal = a.bal + dp; return o; }
      if (t.pnl < 0) ++losses; else if (t.pnl > 0) losses = 0;
      if (pol.dll > 0 && dp <= -pol.dll + 1) break;
    }
    if (!traded) continue;
    ++days; a.bal += dp; best = std::max(best, dp);
    if (a.mode >= 1) trail(a, a.bal);
    const double prof = a.bal - P.start;
    if (prof >= P.target && days >= P.mindays && (P.cons <= 0 || best <= P.cons * prof + 1e-6)) { o.pass = true; o.days = days; o.bal = a.bal; o.idx = s0 + k + 1; return o; }
  }
  o.days = days; o.bal = a.bal; return o;
}

static int NSTART = 0; static const int SEEDS = 10;
struct Stat { double pass = 0, n = 0; std::vector<int> d; };
static Stat eval_all(const Plan& P, const Pol& pol, std::vector<std::pair<int, uint64_t>>* passes = nullptr, double start_bal = -1, int seeds = SEEDS) {
  Stat st;
  for (int s0 = 0; s0 < NSTART; ++s0) for (int sd = 0; sd < seeds; ++sd) {
    uint64_t seed = (uint64_t)s0 * 7919ULL + sd * 104729ULL + 12345; EvalR r = run_eval(P, pol, s0, seed, start_bal);
    st.n++; if (r.pass) { st.pass++; st.d.push_back(r.days); if (passes) passes->push_back({r.idx, seed ^ 0xABCDEFULL}); }
  }
  return st;
}
static void pr(const char* name, const Stat& s) {
  std::vector<int> d = s.d; std::sort(d.begin(), d.end());
  double pr = s.n ? s.pass / s.n : 0;
  printf("  %-58s pass %6.2f %%  evals/funded %5.2f  median days %3d  p90 %3d  (n %.0f)\n", name, 100 * pr, pr > 0 ? 1 / pr : 0.0,
         d.empty() ? 0 : d[d.size() / 2], d.empty() ? 0 : d[(size_t)(0.9 * (d.size() - 1))], s.n);
}

// Funded stage after a pass: zero-edge trades 1/day at 09:30 through payout_sim::run_account.
static void funded(const std::vector<std::pair<int, uint64_t>>& passes, double pass_rate, const char* label) {
  for (const char* pn : {"select_flex_50k", "select_daily_50k"}) {
    const payout::Plan* pl = nullptr; for (auto& p : payout::plans()) if (p.name == pn) pl = &p;
    for (auto cfg : std::vector<std::pair<double, double>>{{400, 1}, {400, 2}, {1000, 1}}) {
      double paid = 0, any = 0, n = 0; std::vector<int> fd;
      for (auto& ps : passes) {
        int s0 = ps.first; uint64_t seed = ps.second; if (s0 >= (int)D.size() - 5) continue;
        int H = std::min<int>(250, (int)D.size() - s0);
        std::vector<std::vector<payout::Trade>> tr(H); std::vector<const std::vector<payout::Trade>*> ptr(s0, nullptr);
        for (int k = 0; k < H; ++k) {
          const Day& d = D[s0 + k]; int q; double sp, tp;
          if (size_it(d, cfg.first, cfg.first * cfg.second, 40, 0.25, q, sp, tp)) { TR t = walk(d, 90, rdir(seed), q, sp, tp, nullptr, 0); if (t.ok) tr[k].push_back({t.pnl, t.mae, t.mfe}); }
        }
        for (auto& v : tr) ptr.push_back(&v);
        payout::RunOut o = payout::run_account(*pl, ptr, s0, H);
        n++; paid += o.paid_sum; if (o.paid) { any++; fd.push_back(o.first_pay); }
      }
      std::sort(fd.begin(), fd.end());
      const double take = n ? 0.9 * paid / n : 0;
      printf("    %-16s funded %s risk $%.0f %.0fR: P(any payout) %5.1f %%  median 1st payout day %3d  take-home/funded $%6.0f"
             "  → per eval $%5.0f  EV at $80 fee %+6.0f\n", pn, label, cfg.first, cfg.second, n ? 100 * any / n : 0, fd.empty() ? 0 : fd[fd.size() / 2],
             take, pass_rate * take, pass_rate * take - 80);
    }
  }
}

int main() {
  load();
  NSTART = (int)D.size() - 60;   // starts 2010-07 → ~2026-07 (leave room after the last start)
  printf("days %zu (%d → %d), starts %d × %d seeds\n\n", D.size(), D.front().ymd, D.back().ymd, NSTART, SEEDS);
  const char* MN[3] = {"STATIC", "EOD trail", "INTRADAY trail"};

  printf("C1 — 50K $2,000 DD / $3,000 target / 50 %% consistency / 2 days; recipe: target $1,500, stop = all the room, 1 trade/day\n");
  std::vector<std::pair<int, uint64_t>> passes_eod;
  for (int m = 0; m < 3; ++m) {
    Plan P{50000, 2000, 3000, 0.5, 2, 40, m}; Pol pol; pol.kind = 0; pol.perday = 1500;
    Stat s = eval_all(P, pol, m == 1 ? &passes_eod : nullptr); char b[128]; snprintf(b, sizeof b, "%s 09:30 stop≈0.25 ATR", MN[m]); pr(b, s);
  }
  for (int slot : {120, 300}) for (double k : {0.1, 0.5}) {
    Plan P{50000, 2000, 3000, 0.5, 2, 40, 1}; Pol pol; pol.kind = 0; pol.perday = 1500; pol.slots = {slot}; pol.k_atr = k;
    char b[128]; snprintf(b, sizeof b, "EOD trail %02d:%02d stop≈%.2f ATR", (S0 + slot) / 60, (S0 + slot) % 60, k); pr(b, eval_all(P, pol, nullptr, -1, 3));
  }
  { Plan P{50000, 2000, 3000, 0.4, 3, 40, 1}; Pol pol; pol.kind = 0; pol.perday = 1200; pr("Tradeify Select 50K real eval (40 % / 3 days), EOD, $1,200/day", eval_all(P, pol)); }
  { COST = 0; Plan P{50000, 2000, 3000, 0.5, 2, 40, 0}; Pol pol; pol.kind = 0; pol.perday = 1500;
    pr("STATIC, NO COST (checks the video's arithmetic, expect ~32.65)", eval_all(P, pol)); COST = 3.0; }

  printf("\nC2 — DD/target ratio (same recipe, per-day target = 50 %% of target)\n");
  for (int m = 0; m < 2; ++m) {
    Plan a{25000, 1250, 1500, 0.5, 2, 10, m}; Pol p; p.kind = 0; p.perday = 750; char b[96]; snprintf(b, sizeof b, "%s 25K $1,250 / $1,500", MN[m]); pr(b, eval_all(a, p));
    Plan c{150000, 4500, 9000, 0.5, 2, 120, m}; Pol q; q.kind = 0; q.perday = 4500; snprintf(b, sizeof b, "%s 150K $4,500 / $9,000", MN[m]); pr(b, eval_all(c, q));
  }

  printf("\nC3 — spectrum, 50K EOD, 1 trade/day 09:30, target 1.5R capped at $1,500/day\n");
  std::vector<std::pair<int, uint64_t>> passes_slow;
  for (double f : {1.0, 0.5, 0.25, 0.125, 0.0625}) {
    Plan P{50000, 2000, 3000, 0.5, 2, 40, 1}; Pol pol; pol.kind = f >= 1 ? 0 : 1; pol.risk = 2000 * f; pol.rr = 1.5; pol.perday = 1500;
    Stat s = eval_all(P, pol, f == 0.125 ? &passes_slow : nullptr, -1, f >= 0.25 ? SEEDS : 4); char b[96]; snprintf(b, sizeof b, "risk %3.0f %% of DD ($%.0f)", 100 * f, 2000 * f); pr(b, s);
  }

  printf("\nC4 — daily loss limit, slow trader: $250 risk 1.5R, up to 4 trades/day (09:30 10:30 11:30 13:00), 50K EOD\n");
  Pol slow; slow.kind = 1; slow.risk = 250; slow.rr = 1.5; slow.slots = {90, 150, 210, 300}; slow.perday = 1500;
  Plan P50{50000, 2000, 3000, 0.5, 2, 40, 1};
  for (double dll : {0.0, 1000.0, 500.0}) { Pol p = slow; p.dll = dll; char b[64]; snprintf(b, sizeof b, "DLL %s", dll > 0 ? (dll > 600 ? "$1,000" : "$500") : "none"); pr(b, eval_all(P50, p, nullptr, -1, 4)); }

  printf("\nC5 — size up once in profit on the day (same slow base)\n");
  pr("fixed $250", eval_all(P50, slow, nullptr, -1, 4));
  { Pol p = slow; p.up_after = 250; p.up_mult = 2; pr("2x risk after day P&L >= +$250", eval_all(P50, p, nullptr, -1, 4)); }
  { Pol p = slow; p.house = true; pr("house money: risk = $250 + day P&L", eval_all(P50, p, nullptr, -1, 4)); }

  printf("\nC6 — martingale: base $125 1:1, 4 trades/day, double after each loss until a win or breach (50K EOD)\n");
  { Pol p = slow; p.risk = 125; p.rr = 1; pr("fixed $125 1:1", eval_all(P50, p, nullptr, -1, 4)); p.mart = true; pr("martingale from $125 1:1", eval_all(P50, p, nullptr, -1, 4)); }

  printf("\nC7 — near breach (50K STATIC, balance = floor + $100, needs +$4,900): one bet into 08:30 CPI/NFP, exit 08:45\n");
  printf("  fair-game bound 100 / 5,000 = 2.00 %%\n");
  for (int q : {10, 20, 40}) for (int cost_on = 1; cost_on >= 0; --cost_on) for (int ff = 0; ff < 2; ++ff) {
    double n = 0, win = 0, surv = 0, sg = 0;
    for (auto& d : D) {
      if (!(d.cpi || d.nfp) || std::isnan(d.o[29])) continue;
      for (int dir : {1, -1}) {
        Acct a{48100, 48000, 50000, 2000, 50100, 0};
        COST = cost_on ? 3.0 : 0.0;
        double c = COST * q, sp = (100.0 - c) / (MNQ * q), tp = (4900.0 + c) / (MNQ * q);
        n++; if (sp <= 0) { COST = 3.0; continue; }
        TR t = walk(d, 29, dir, q, sp, tp, &a, 48100, 45, ff);
        COST = 3.0; double pnl = t.pnl;
        if (t.breach || 48100 + pnl <= 48000) continue;
        surv++; sg += pnl; if (pnl >= 4900 - 1e-6) win++;
      }
    }
    printf("  %2d MNQ cost %-3s %-15s P(pass) %5.2f %%  P(survive) %5.1f %%  mean gain if survive $%5.0f  (n %.0f)\n", q, cost_on ? "on" : "off",
           ff ? "favourable 1st" : "adverse 1st", 100 * win / n, 100 * surv / n, surv ? sg / surv : 0, n);
  }
  { Plan P{50000, 2000, 3000, 0.0, 2, 40, 0}; Pol p; p.kind = 1; p.risk = 50; p.rr = 1;
    pr("keep trading: $50 risk 1:1 1/day from floor+$100 (no consistency)", eval_all(P, p, nullptr, 48100, 2)); }

  printf("\nC8 — funded after the C1 recipe passes (EOD trail eval); zero-edge funded trades, 250 days, take-home = 90 %%\n");
  { Plan P{50000, 2000, 3000, 0.5, 2, 40, 1}; Pol pol; pol.kind = 0; pol.perday = 1500;
    std::vector<std::pair<int, uint64_t>> ps; Stat s = eval_all(P, pol, &ps, -1, 3); funded(ps, s.pass / s.n, "after max-aggression eval"); }
  { Plan P{50000, 2000, 3000, 0.5, 2, 40, 1}; Pol pol; pol.kind = 1; pol.risk = 250; pol.rr = 1.5; pol.perday = 1500;
    std::vector<std::pair<int, uint64_t>> ps; Stat s = eval_all(P, pol, &ps, -1, 1); funded(ps, s.pass / s.n, "after $250-risk eval    "); }
  return 0;
}
