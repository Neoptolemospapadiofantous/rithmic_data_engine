// 2026-10-30 ny_e2e.cpp (founder: "validate the full end to end process … cap on the day … trade only on the best times with the most
// profit, if all have positive EV then we do all … prop firms … high win rate because of drawdown … vwap, the levels, ema for the entry
// … validate the entry with volume profile or delta or both or aggression from the book map" + "and also have trailing").
// This program only GENERATES the candidate trades; the selection, the daily caps, the filters and the prop simulation are done
// walk-forward by scripts/../ny_e2e.py on its output (one row per trade × exit). Everything below is fixed before the run.
//  SESSION NY 09:30-15:55, session VWAP from 09:30 (typical price × volume, volume-weighted SD), usable from 09:35. Slots by entry
//          time: 09:35-10:00 · 10:00-10:30 · 10:30-11:00 · 11:00-12:00 · 12:00-15:40.
//  TREND   G0 VWAP slope over min(30, minutes since 09:30) beyond ±0.2 SD · G1 G0 + the 10:00 path (|10:00 close − 09:30 open| /
//          09:30-10:00 range ≥ 0.55) on the gap side (gap ≥ 0.1 ATR) — G1 exists only after 10:00. Trades only in the trend direction.
//  ENTRY   (fast entries off a level, market at the signal bar's close)
//          EW wick: bar pokes through VWAP / the ±1 SD band on the trend side, closes back, wick ≥ half the bar
//          EB the same wick, entry on a stop 1 tick past the wick bar within 3 bars
//          EL leave: price touched VWAP / the ±1 SD band (± 0.1 SD) in the last 10 bars, now closes 0.25 SD beyond it, EMA 7/9 agree
//          EC EMA 7 crosses EMA 9 in the trend direction with price on that side of VWAP (no level)
//  STOP    level entries: the level ∓ 0.5 SD (min 2 pts) · EC: 0.10 × daily ATR.
//  EXIT    X0 hold to 15:55 · X1 2R target · R1 break-even at 1R, hold · R2 trail 1R behind the best once 1R up · R3 trail 0.5R ·
//          R5 exit at the next open after a 1m close back across EMA 9, once 1R up. Trails move on closed bars.
//  CELLS   entry × trend × slot × exit, one position per cell.
//  FEATURES recorded at the signal bar (the script judges them, they never select here):
//          dlt  cumulative aggressor delta since 09:30 agrees (+1) / against (−1) / no data (0) — NQ 2023-03 → 2026-03 + 2026-09 →
//          d5   the last 5 minutes' delta agrees / against / none
//          bk   resting book imbalance (bid − ask)/(bid + ask) within 10 bps agrees / against / none (NQ 2023-03 → 2026-03)
//          poc  entry on the trade's side of today's developing POC (1-pt bins of typical-price volume from 09:30) +1 / −1
//          va   entry beyond yesterday's value area in the trade direction +1, inside 0, beyond on the other side −1
//          vix  prior VIX close · news FOMC / NFP / CPI / PPI / big-tech earnings day
//          gp   +1 the trade is in the direction of the session-open gap vs the prior RTH close, −1 against, 0 no gap / roll window
//          or   +1 entry beyond the session's first-15-min range in the trade direction (only after S0+15), −1 not, 0 before S0+15
//          gz   |session open − prior RTH close| / prior RTH close in %   (2026-10-30, gap-size skip idea)
//          RLOCK=1 (split exits): once the runner is 2R in profit its stop moves to +1R instead of staying at break-even
//          on   1 the overnight range (18:00 → session open) is > 0.6 × the prior RTH range, else 0   (2026-10-30, context ideas)
//          rv   the signal bar's volume / the average of the 20 bars before it (2026-10-30, volume confirmation)
// Output CSV (stdout): cell fields, date, entry epoch, dir, entry, exit epoch, exit, pts, atr, dlt, d5, bk, poc, va, vix, news.
//  FIXED=1 (2026-10-30, founder: "we need to get to the 10-15 points margin"): the exit set is replaced by fixed targets T 10 / 15 pts
//          × stops S 10 / 15 / 20 / 30 pts / the level stop (level ∓ 0.5 SD), all in points AT TODAY'S ATR (scaled by ATR / 307 on
//          each day), flat at 15:55 if neither is hit. Exit names T<t>S<s> (S0 = level stop).
//  SPLIT=1 (2026-10-30, founder: "test 1/1"): exits = Q1 1:1 (target = the level stop distance) and two contracts, one off at the
//          target, one held to 15:55 (pts reported PER CONTRACT, the average of the two): P10 / P15 / P1R = first contract off at +10 /
//          +15 pts (today's ATR) / 1R, stop unchanged for the runner; P10B / P15B / P1RB = the same with the runner's stop moved to
//          break-even once the first contract is off. Level stop throughout.
//  TRAIL=1 (2026-10-30, founder: "it looks too tight. hows the trail" / "what is the SL"): two contracts, the first off at 1R; the stop
//          is the level ∓ K SD with K = 0.5 / 0.75 / 1.0 (EMA-cross entries: 0.10 × ATR × K / 0.5); the runner after the first is off:
//          BE stop to break-even · TR trail 1R behind the best price · E9 exit at the next open after a 1m close back across EMA 9 ·
//          VW exit at the next open after a 1m close back across VWAP. Runner held to 15:55 otherwise. pts per contract.
//          Every mode also writes the stop distance in points ("stp", raw) as the last column.
//  SESS=asia|london (2026-10-30, founder: "Asia and London sessions should have an edge no?" → "yes run it"): the same pipeline on
//          another session. Session open S0 / flat time (tday_min, minutes since 18:00 ET): NY 930 / 1315 (09:30 / 15:55), Asia 0 / 535
//          (18:00 / 02:55), London 540 / 925 (03:00 / 09:25). VWAP restarts at S0; entries S0+5 → flat−15; slots S0+5..30 · 30..60 ·
//          60..90 · 90..150 · 150+ (names kept as the NY clock labels 0935/1000/1030/1100/1200 = the same offsets); the G1 path check at
//          S0+30 against the session's own open, gap = session open − the prior RTH close (≥ 0.1 ATR). Default = NY, unchanged.
//  LIMIT=L0|LH|LL (with SPLIT=1; 2026-10-30, founder: "simulate the limit order entries"): wick (EW), level-leave (EL) and EMA-cross
//          (EC) entries become a limit order after the signal bar: L0 one tick better than the signal close, valid 3 bars · LH halfway
//          back to the level (EC: to VWAP), valid 5 bars · LL at the level + 1 tick, valid 10 bars. A buy fills only when a later bar
//          trades 1 tick BELOW the limit (at the open if it opens below); not filled in time = no trade. Same stop PRICE as the market
//          version, so a better fill means a smaller R; if the fill bar also reaches the stop it is a full loss. Wick + break (EB) stays
//          a stop entry. Column "lim" = 1 for a limit fill (the script charges it the limit cost).
//  SLOPE=x / STOPK=k (2026-10-30, robustness: "more tests"): the VWAP-slope threshold (default 0.2 SD) and the level stop distance
//          (default 0.5 SD; the EMA-cross stop scales with it, 0.10 × ATR × k / 0.5). Defaults reproduce the plan exactly.
// Usage: ny_e2e [NQ|ES] > out.csv
#include "research/meta.hpp"
#include <cstdio>
#include <fstream>
#include <map>
using namespace lab;
enum { NEn = 4, NG = 2, NB = 5, NX = 12 };
static const char* EN[NEn] = {"EW", "EB", "EL", "EC"};
static const char* GN[NG] = {"G0", "G1"};
static const char* BN[NB] = {"0935", "1000", "1030", "1100", "1200"};
static const char* XN[NX] = {"X0", "X1", "R1", "R2", "R3", "R5", "", "", "", ""};
static const char* FXN[NX] = {"T10S10", "T10S15", "T10S20", "T10S30", "T10S0", "T15S10", "T15S15", "T15S20", "T15S30", "T15S0"};
static const char* TXN[12] = {"K05BE", "K05TR", "K05E9", "K05VW", "K075BE", "K075TR", "K075E9", "K075VW", "K10BE", "K10TR", "K10E9", "K10VW"};
static const char* SXN[7] = {"Q1", "P10", "P10B", "P15", "P15B", "P1R", "P1RB"};
static const double FT[NX] = {10, 10, 10, 10, 10, 15, 15, 15, 15, 15}, FS[NX] = {10, 15, 20, 30, 0, 10, 15, 20, 30, 0};
int main(int argc, char** argv) {
  const std::string sess = getenv("SESS") ? getenv("SESS") : "ny";
  const double SLP = getenv("SLOPE") ? atof(getenv("SLOPE")) : 0.2, STK = getenv("STOPK") ? atof(getenv("STOPK")) : 0.5;
  const int S0 = sess == "asia" ? 0 : sess == "london" ? 540 : 930, SF = sess == "asia" ? 535 : sess == "london" ? 925 : 1315, SE = SF + 5;
  const std::string sym = argc > 1 ? argv[1] : "NQ"; const double tick = 0.25, bin = sym == "ES" ? 0.25 : 1.0;
  std::set<int> fomc; { std::ifstream f("data/edge_lab/cache/fomc.txt"); std::string l; while (std::getline(f, l)) { int y, mo, d; if (sscanf(l.c_str(), "%d-%d-%d", &y, &mo, &d) == 3) fomc.insert(y * 10000 + mo * 100 + d); } }
  paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw("data/edge_lab/cache", sym, s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix); load_events("data/edge_lab/cache", s); load_book("data/edge_lab/cache", sym, s);
  std::vector<float> E7(s.size()), E9(s.size());
  for (size_t i = 0; i < s.size(); ++i) { const bool rs = i == 0 || s.t[i] - s.t[i - 1] > 1800;
    E7[i] = rs ? s.c[i] : E7[i - 1] + (s.c[i] - E7[i - 1]) * (2.0 / 8); E9[i] = rs ? s.c[i] : E9[i - 1] + (s.c[i] - E9[i - 1]) * (2.0 / 10); }
  std::vector<float> VW(s.size(), NAN), SD(s.size(), NAN), DL(s.size(), NAN), POC(s.size(), NAN); std::vector<int> since(s.size(), -1);
  { double pv = 0, pq = 0, vv = 0, dl = 0; int64_t t0 = 0; bool on = false; int prevD = -2; std::map<long, double> prof; long pk = 0; double pmax = -1;
    for (size_t i = 0; i < s.size(); ++i) { const int di = s.day_of[i]; if (di < 0) { on = false; continue; } const int tm = tday_min(s.t[i]);
      if (tm < S0 || tm >= SE) { on = false; continue; }
      if (!on || di != prevD) { pv = pq = vv = dl = 0; t0 = s.t[i]; on = true; prevD = di; prof.clear(); pmax = -1; }
      const double p = (s.h[i] + s.l[i] + s.c[i]) / 3.0, v = std::max(1.0f, s.v[i]); pv += p * v; pq += p * p * v; vv += v; dl += 2.0 * s.bv[i] - s.v[i];
      const long b = std::lround(p / bin); const double bv = (prof[b] += v); if (bv > pmax) { pmax = bv; pk = b; }
      VW[i] = (float)(pv / vv); SD[i] = (float)std::sqrt(std::max(0.0, pq / vv - (pv / vv) * (pv / vv))); since[i] = (int)((s.t[i] - t0) / 60);
      DL[i] = (float)dl; POC[i] = (float)(pk * bin); } }
  std::vector<int> pgap(s.days.size(), 0);
  for (size_t di = 0; di < s.days.size(); ++di) { const Day& d = s.days[di]; if (!d.ok) continue;
    double hi = -1e18, lo = 1e18, so = NAN; long b10 = -1;
    for (int i = d.b0; i < d.b1 && tday_min(s.t[i]) <= S0 + 30; ++i) { if (tday_min(s.t[i]) < S0) continue; if (std::isnan(so)) so = s.o[i];
      hi = std::max(hi, (double)s.h[i]); lo = std::min(lo, (double)s.l[i]); if (tday_min(s.t[i]) == S0 + 30) b10 = i; }
    if (b10 < 0 || std::isnan(so)) continue; const double mv = s.c[b10] - so, path = std::fabs(mv) / std::max(hi - lo, 1.0); if (path < 0.55) continue;
    const int md = mv > 0 ? 1 : -1;
    if (!d.rollwin && !std::isnan(d.pc) && d.atr > 0) { const double g = (so - d.pc) / d.atr; if (std::fabs(g) >= 0.1 && (g > 0 ? 1 : -1) == md) pgap[di] = md; } }
  std::vector<double> sopen(s.days.size(), NAN), orh(s.days.size(), NAN), orl(s.days.size(), NAN); std::vector<int> wideOn(s.days.size(), 0);
  { double prevRange = NAN;
    for (size_t di = 0; di < s.days.size(); ++di) { const Day& d = s.days[di]; double oh = -1e18, ol = 1e18, rh = -1e18, rl = 1e18;
      for (int i = d.b0; i < d.b1; ++i) { const int tm = tday_min(s.t[i]);
        if (tm < S0) { oh = std::max(oh, (double)s.h[i]); ol = std::min(ol, (double)s.l[i]); }
        if (tm >= S0 && std::isnan(sopen[di])) sopen[di] = s.o[i];
        if (tm >= S0 && tm < S0 + 15) { orh[di] = std::isnan(orh[di]) ? s.h[i] : std::max(orh[di], (double)s.h[i]); orl[di] = std::isnan(orl[di]) ? s.l[i] : std::min(orl[di], (double)s.l[i]); }
        if (tm >= 930 && tm < 1320) { rh = std::max(rh, (double)s.h[i]); rl = std::min(rl, (double)s.l[i]); } }
      if (!std::isnan(prevRange) && oh > ol) wideOn[di] = (oh - ol) > 0.6 * prevRange;
      if (rh > rl) prevRange = rh - rl; } }
  size_t xj = 0; double xp = 0;
  const bool fixed = getenv("FIXED") != nullptr, split = getenv("SPLIT") != nullptr, trail = getenv("TRAIL") != nullptr; const int nx = trail ? 12 : split ? 7 : fixed ? 10 : 6;
  // first contract off at 1R; runner: 0 BE · 1 trail 1R · 2 EMA 9 close · 3 VWAP close (both checked on closed bars, exit next open)
  auto sim3 = [&](size_t j0, double e, int dir, double stD, int rm) -> double {
    const int di = s.day_of[j0 - 1]; double stP = e - dir * stD, ra = NAN, best = e; bool flag = false; const double tg = e + dir * stD;
    for (size_t j = j0; j < s.size() && s.day_of[j] == di; ++j) { xj = j;
      if (tday_min(s.t[j]) >= SF || flag || dir * (s.o[j] - stP) <= 0) { xp = s.o[j]; const double rb = dir * (s.o[j] - e); return std::isnan(ra) ? rb : (ra + rb) / 2; }
      if (dir > 0 ? s.l[j] <= stP : s.h[j] >= stP) { xp = stP; const double rb = dir * (stP - e); return std::isnan(ra) ? rb : (ra + rb) / 2; }
      if (std::isnan(ra) && (dir > 0 ? s.h[j] >= tg : s.l[j] <= tg)) { ra = stD; if (rm == 0) stP = e; }
      best = dir > 0 ? std::max(best, (double)s.h[j]) : std::min(best, (double)s.l[j]);
      if (!std::isnan(ra)) {
        if (rm == 1) { const double p = best - dir * stD; if (dir * (p - stP) > 0) stP = p; }
        if (rm == 2 && dir * (s.c[j] - E9[j]) < 0) flag = true;
        if (rm == 3 && !std::isnan(VW[j]) && dir * (s.c[j] - VW[j]) < 0) flag = true; } }
    return NAN; };
  // two contracts: A off at tgD, B runs to 15:55; be = B's stop to entry once A is off. Returns per-contract average.
  const bool rlock = getenv("RLOCK") != nullptr;
  auto sim2 = [&](size_t j0, double e, int dir, double stD, double tgD, bool be) -> double {
    const int di = s.day_of[j0 - 1]; double stP = e - dir * stD, ra = NAN, bst = e; const double tg = e + dir * tgD;
    for (size_t j = j0; j < s.size() && s.day_of[j] == di; ++j) { xj = j;
      if (tday_min(s.t[j]) >= SF || dir * (s.o[j] - stP) <= 0) { xp = s.o[j]; const double rb = dir * (s.o[j] - e); return std::isnan(ra) ? rb : (ra + rb) / 2; }
      if (dir > 0 ? s.l[j] <= stP : s.h[j] >= stP) { xp = stP; const double rb = dir * (stP - e); return std::isnan(ra) ? rb : (ra + rb) / 2; }
      if (std::isnan(ra) && (dir > 0 ? s.h[j] >= tg : s.l[j] <= tg)) { ra = tgD; if (be) stP = e; }
      if (rlock && !std::isnan(ra)) { bst = dir > 0 ? std::max(bst, (double)s.h[j]) : std::min(bst, (double)s.l[j]);
        if (dir * (bst - e) >= 2 * stD && dir * (e + dir * stD - stP) > 0) stP = e + dir * stD; } }
    return NAN; };
  auto simf = [&](size_t j0, double e, int dir, double stD, double tgD) -> double {
    const int di = s.day_of[j0 - 1]; const double stP = e - dir * stD, tg = e + dir * tgD;
    for (size_t j = j0; j < s.size() && s.day_of[j] == di; ++j) { xj = j;
      if (tday_min(s.t[j]) >= SF || dir * (s.o[j] - stP) <= 0) { xp = s.o[j]; return dir * (s.o[j] - e); }
      if (dir > 0 ? s.l[j] <= stP : s.h[j] >= stP) { xp = stP; return dir * (stP - e); }
      if (dir > 0 ? s.h[j] >= tg : s.l[j] <= tg) { xp = tg; return tgD; } }
    return NAN; };
  auto sim = [&](size_t j0, double e, int dir, double stD, int x) -> double {
    const int di = s.day_of[j0 - 1]; double stP = e - dir * stD, best = e; bool flag = false; const double tg = x == 1 ? e + dir * 2 * stD : NAN;
    for (size_t j = j0; j < s.size() && s.day_of[j] == di; ++j) { xj = j;
      if (tday_min(s.t[j]) >= SF || flag || dir * (s.o[j] - stP) <= 0) { xp = s.o[j]; return dir * (s.o[j] - e); }
      if (dir > 0 ? s.l[j] <= stP : s.h[j] >= stP) { xp = stP; return dir * (stP - e); }
      if (x == 1 && (dir > 0 ? s.h[j] >= tg : s.l[j] <= tg)) { xp = tg; return 2 * stD; }
      best = dir > 0 ? std::max(best, (double)s.h[j]) : std::min(best, (double)s.l[j]);
      const bool up1 = dir * (best - e) >= stD; auto raise = [&](double p) { if (dir * (p - stP) > 0) stP = p; };
      if (x == 2 && up1) raise(e);
      if (x == 3 && up1) raise(best - dir * stD);
      if (x == 4 && up1) raise(best - dir * 0.5 * stD);
      if (x == 5 && up1 && dir * (s.c[j] - E9[j]) < 0) flag = true; }
    return NAN; };
  static int64_t busy[NEn][NG][NB][NX]; size_t lastAt[3] = {0, 0, 0}; int lastDay = -1;
  printf("entry,gate,slot,exit,date,te,dir,E,tx,xp,pts,atr,dlt,d5,bk,poc,va,vix,news,rv,stp,lim,gp,or,on,gz\n");
  for (size_t i = 31; i + 4 < s.size(); ++i) {
    const int di = s.day_of[i]; if (di < 0 || s.day_of[i + 1] != di) continue; const Day& d = s.days[di];
    if (!d.ok || d.rollwin || !(d.atr > 0) || d.date > 20261023) continue;
    if (di != lastDay) { lastAt[0] = lastAt[1] = lastAt[2] = 0; lastDay = di; }
    const int tm = tday_min(s.t[i]); if (tm < S0 + 5 || tm >= SF - 15) continue;
    if (since[i] < 5 || !(SD[i] > 0) || std::isnan(VW[i]) || std::isnan(VW[i - 1])) continue;
    const int bk = tm < S0 + 30 ? 0 : tm < S0 + 60 ? 1 : tm < S0 + 90 ? 2 : tm < S0 + 150 ? 3 : 4;
    const int lb = std::min(30, since[i]); const double slope = (VW[i] - VW[i - lb]) / SD[i]; const int sdir = slope > SLP ? 1 : slope < -SLP ? -1 : 0;
    const int gdir[NG] = {sdir, tm > S0 + 30 && pgap[di] == sdir ? sdir : 0};
    const double rg = s.h[i] - s.l[i];
    // level touches for EL (levels −1, 0, +1 SD)
    for (int lv = -1; lv <= 1; ++lv) { const double L = VW[i] + lv * SD[i]; if (s.l[i] <= L + 0.1 * SD[i] && s.h[i] >= L - 0.1 * SD[i]) lastAt[lv + 1] = i; }
    if (!sdir) continue; const int dir = sdir;
    struct Sig { int en; double L; size_t j0; double E, stD; };
    std::vector<Sig> sigs;
    for (int lv = -1; lv <= 1; ++lv) { if (dir * lv < 0) continue; const double L = VW[i] + lv * SD[i];
      const bool wick = rg > 0 && (dir > 0 ? (s.l[i] <= L && s.c[i] > L && std::min(s.o[i], s.c[i]) - s.l[i] >= 0.5 * rg)
                                           : (s.h[i] >= L && s.c[i] < L && s.h[i] - std::max(s.o[i], s.c[i]) >= 0.5 * rg));
      if (wick) {
        sigs.push_back({0, L, i + 1, s.c[i], std::max(2.0, dir * (s.c[i] - (L - dir * STK * SD[i])))});
        const double trig = dir > 0 ? s.h[i] + tick : s.l[i] - tick, ext = dir > 0 ? s.l[i] : s.h[i];
        for (size_t j = i + 1; j <= i + 3 && s.day_of[j] == di; ++j) {
          if (dir > 0 ? s.l[j] <= ext - tick : s.h[j] >= ext + tick) break;
          if (dir > 0 ? s.h[j] >= trig : s.l[j] <= trig) { const double E = dir > 0 ? std::max((double)s.o[j], trig) : std::min((double)s.o[j], trig);
            if (j + 1 < s.size() && s.day_of[j + 1] == di) sigs.push_back({1, L, j + 1, E, std::max(2.0, dir * (E - (L - dir * STK * SD[i])))}); break; } } }
      const size_t la = lastAt[lv + 1];
      if (la && la != i && i - la <= 10 && dir * (s.c[i] - (L + dir * 0.25 * SD[i])) >= 0 && dir * (s.c[i - 1] - (VW[i - 1] + lv * SD[i - 1] + dir * 0.25 * SD[i - 1])) < 0 && dir * (E7[i] - E9[i]) > 0)
        sigs.push_back({2, L, i + 1, s.c[i], std::max(2.0, dir * (s.c[i] - (L - dir * STK * SD[i])))}); }
    if (dir * (E7[i] - E9[i]) > 0 && dir * (E7[i - 1] - E9[i - 1]) <= 0 && dir * (s.c[i] - VW[i]) > 0)
      sigs.push_back({3, VW[i], i + 1, s.c[i], std::max(2.0, 0.10 * d.atr * STK / 0.5)});
    if (sigs.empty()) continue;
    const int fdl = d.flow ? (dir * DL[i] > 0 ? 1 : -1) : 0;
    double d5 = 0; for (size_t j = i - 4; j <= i; ++j) d5 += 2.0 * s.bv[j] - s.v[j]; const int fd5 = d.flow ? (dir * d5 > 0 ? 1 : -1) : 0;
    const int fbk = std::isnan(s.qimb[i]) ? 0 : (dir * s.qimb[i] > 0 ? 1 : -1);
    const int fpoc = dir * (s.c[i] - POC[i]) > 0 ? 1 : -1;
    double vavg = 0; for (size_t j = i - 20; j < i; ++j) vavg += s.v[j]; vavg /= 20; const double rv = vavg > 0 ? s.v[i] / vavg : 0;   // signal-bar volume vs the last 20 min
    const int fva = std::isnan(d.pvah) ? 9 : dir > 0 ? (s.c[i] > d.pvah ? 1 : s.c[i] < d.pval ? -1 : 0) : (s.c[i] < d.pval ? 1 : s.c[i] > d.pvah ? -1 : 0);
    const int news = d.fomc || d.nfp || d.cpi || d.ppi || d.earn;
    const int fgp = (d.rollwin || std::isnan(d.pc) || std::isnan(sopen[di]) || sopen[di] == d.pc) ? 0 : (dir * (sopen[di] - d.pc) > 0 ? 1 : -1);
    const int forr = (tm < S0 + 15 || std::isnan(orh[di])) ? 0 : ((dir > 0 ? s.c[i] > orh[di] : s.c[i] < orl[di]) ? 1 : -1);
    const int fon = wideOn[di];
    const double fgz = (std::isnan(d.pc) || std::isnan(sopen[di])) ? 0 : 100.0 * std::fabs(sopen[di] - d.pc) / d.pc;
    const char* lim = getenv("LIMIT");
    for (const Sig& g0 : sigs) for (int gt = 0; gt < NG; ++gt) { if (gdir[gt] != dir) continue;
      for (int x = 0; x < nx; ++x) { int64_t& b = busy[g0.en][gt][bk][x]; if (s.t[g0.j0 - 1] < b) continue;
        Sig g = g0; int isLim = 0; size_t jf = 0; double sameBarLoss = NAN;
        if (lim && g0.en != 1) {   // limit entry: find the fill
          const std::string lm = lim; const int W = lm == "L0" ? 3 : lm == "LH" ? 5 : 10;
          double P = lm == "L0" ? g0.E - dir * tick : lm == "LH" ? std::round((g0.E + g0.L) / 2 / tick) * tick : g0.L + dir * tick;
          if (dir * (g0.E - P) < 0) P = g0.E - dir * tick;   // never worse than the signal close
          const double stopP = g0.E - dir * g0.stD; bool filled = false;
          for (size_t j = g0.j0; j < g0.j0 + W && j < s.size() && s.day_of[j] == di && tday_min(s.t[j]) < SF - 15; ++j) {
            if (dir > 0 ? s.l[j] <= P - tick : s.h[j] >= P + tick) {
              const double F = dir > 0 ? std::min((double)s.o[j], P) : std::max((double)s.o[j], P); filled = true; jf = j;
              if (dir * (F - stopP) < 1.0) { filled = false; break; }
              g.E = F; g.stD = dir * (F - stopP); g.j0 = j + 1;
              if (dir > 0 ? s.l[j] <= stopP : s.h[j] >= stopP) sameBarLoss = dir * (stopP - F);
              break; } }
          if (!filled || g.j0 >= s.size() || s.day_of[g.j0] != di) continue;
          isLim = 1; }
        const double sc = d.atr / 307.0;
        const double tgs[7] = {g.stD, 10 * sc, 10 * sc, 15 * sc, 15 * sc, g.stD, g.stD};
        double stUse = g.stD;
        if (trail) { const double K = x < 4 ? 0.5 : x < 8 ? 0.75 : 1.0; stUse = g.en == 3 ? std::max(2.0, 0.10 * d.atr * K / 0.5) : std::max(2.0, dir * (g.E - (g.L - dir * K * SD[i]))); }
        const double r = !std::isnan(sameBarLoss) ? (xj = jf, xp = g.E - dir * g.stD, sameBarLoss) : trail ? sim3(g.j0, g.E, dir, stUse, x % 4) : split ? (x == 0 ? simf(g.j0, g.E, dir, g.stD, g.stD) : sim2(g.j0, g.E, dir, g.stD, tgs[x], x % 2 == 0)) : fixed ? simf(g.j0, g.E, dir, FS[x] > 0 ? FS[x] * sc : g.stD, FT[x] * sc) : sim(g.j0, g.E, dir, g.stD, x); if (std::isnan(r)) continue; b = s.t[xj];
        printf("%s,%s,%s,%s,%d,%lld,%d,%.2f,%lld,%.2f,%.2f,%.1f,%d,%d,%d,%d,%d,%.2f,%d,%.2f,%.2f,%d,%d,%d,%d,%.3f\n", EN[g.en], GN[gt], BN[bk], trail ? TXN[x] : split ? SXN[x] : fixed ? FXN[x] : XN[x], d.date, (long long)s.t[g.j0 - 1], dir, g.E,
               (long long)s.t[xj], xp, r, d.atr, fdl, fd5, fbk, fpoc, fva, std::isnan(d.vix) ? -1.0 : d.vix, news, rv, stUse, isLim, fgp, forr, fon, fgz); } } }
  return 0;
}
