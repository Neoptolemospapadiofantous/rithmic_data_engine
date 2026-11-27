// multi_replay.cpp (2026-11-02) — replays a trend-engine config (built for mode multi) over 1-minute NQ bars from an edge_lab-style
// cache dir, positions managed bar by bar (market entry at the signal print, stop first then target, flat at the engine's
// FLATTEN_EOD / check_eod). One CSV line per trade: date,mode,dir,HH:MM,units,stop_pts,pts,why,mae,day_atr.
// Used by scripts/multi_parity.sh (daily dry-run parity) and for the end-to-end checks in research/README.md 2026-11-02.
// usage: multi_replay CONFIG CACHE_DIR FROM TO [PHASE] [PRINT_FROM]   (dates YYYYMMDD; PRINT_FROM = first date printed)
#include "research/meta.hpp"
#include "execution/trend_strategy.hpp"
#include <cstdio>
#include <fstream>
#include <sstream>
using namespace lab;
int main(int argc, char** argv) {
  if (argc < 5) { fprintf(stderr, "usage: multi_replay CONFIG CACHE_DIR FROM TO [PHASE] [PRINT_FROM]\n"); return 2; }
  setenv("TZ", "America/New_York", 1); tzset();
  std::ifstream cf(argv[1]); std::stringstream ss; ss << cf.rdbuf();
  TrendConfig tc = TrendConfig::from_json_string(ss.str()); if (argc > 5 && argv[5][0]) tc.multi_phase = argv[5];
  OrbConfig rc = OrbConfig::from_file(argv[1]);
  const std::string cache = argv[2]; const int from = atoi(argv[3]), to = atoi(argv[4]), print_from = argc > 6 ? atoi(argv[6]) : 0;
  std::set<int> fomc; paper::VixRegime vix; vix.load("data/regime"); Series s; std::string err;
  if (!load_raw(cache, "NQ", s, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; }
  build_days(s, fomc, vix);
  TrendStrategy st(tc, rc);
  struct P { int dir = 0; double e = 0, stop = 0, tgt = 0, mae = 0; int units = 0; std::string mode; int emin = 0; } pos; double datr = 0;
  bool pend = false; int pdir = 0; double psd = 0, ptp = 0; int pu = 0; std::string pmode;
  bool flat_now = false;
  st.set_signal_callback([&](OrbSignal g, double, const std::string&) {
    if (g == OrbSignal::BUY || g == OrbSignal::SELL) { pend = true; pdir = g == OrbSignal::BUY ? 1 : -1; pu = st.last_units(); if (rc.qty_max > 0 && pu > rc.qty_max) pu = rc.qty_max; /* the order manager caps at qty_max */ psd = st.take_stop_dist(); ptp = st.take_tp_r(); pmode = st.pos_mode(); }
    else flat_now = true; });
  auto real = [](int64_t wall) { std::time_t t = wall; std::tm g{}; gmtime_r(&t, &g); g.tm_isdst = -1; return (int64_t)mktime(&g); };
  int date = 0; double prev_atr = 0;
  auto close_pos = [&](double px, int64_t wall, const char* why) {
    const double pts = pos.dir * (px - pos.e);
    if (date >= print_from) printf("%d,%s,%+d,%02d:%02d,%d,%.2f,%.2f,%s,%.2f,%.2f\n", date, pos.mode.c_str(), pos.dir, pos.emin / 60, pos.emin % 60, pos.units, pos.stop > 0 ? std::fabs(pos.e - pos.stop) : 0.0, pts, why,
           std::min(pos.mae, pts), datr);
    st.notify_trade_filled(pos.dir > 0 ? OrbSignal::SELL : OrbSignal::BUY, why, pts * 2 * pos.units); pos = P{}; (void)wall; };
  for (auto& d : s.days) {
    if (d.date < from || d.date > to || !d.ok) continue;   // the live calendar blocks holiday / early-close sessions
    date = d.date; datr = getenv("STALE_ATR") && prev_atr > 0 ? prev_atr : d.atr; st.reset_session(); { const double ua = getenv("STALE_ATR") ? prev_atr : d.atr; if (ua > 0) st.set_day_atr(ua); prev_atr = d.atr; }
    if (!std::isnan(d.vix)) st.set_vix(d.vix, std::isnan(d.vixc5) ? 0.0 : d.vixc5, std::isnan(d.vixpct) ? 0.5 : d.vixpct, true, std::isnan(d.vixc1) ? 0.0 : d.vixc1); else st.set_vix(0, 0, 0, false);
    for (int i = d.b0; i < d.b1; ++i) {
      const int64_t r = real(s.t[i]); const double o = s.o[i], h = s.h[i], l = s.l[i], c = s.c[i];
      const int wm = (int)((s.t[i] % 86400) / 60);
      const double p[4] = {o, h, l, c};
      for (int k = 0; k < 4; ++k) {
        // 2026-11-11: each print carries a quarter of the bar's volume (was size 1 → every VWAP in the replay was an UNWEIGHTED
        // average of the bars; a VWAP-touch rule (mom_pullback) then disagreed with the research on ~12 % of trades)
        st.on_tick(OrbTick{(r + k * 14) * 1'000'000LL, p[k], (int)std::max(1.0, std::round(s.v[i] / 4.0)), k % 2 == 0});
        if (flat_now) { flat_now = false; if (pos.dir) close_pos(p[k], s.t[i], "eod"); }
        if (pend && !pos.dir) {                      // market entry at this print (the executor sends at the signal)
          pos.dir = pdir; pos.e = p[k]; pos.units = pu; pos.mode = pmode; pos.emin = wm; pos.mae = 0;
          const double sd = psd > 0 ? psd : rc.sl_points; pos.stop = p[k] - pdir * sd;
          const double tr = std::isfinite(ptp) ? ptp : rc.tp_r; pos.tgt = tr > 0 ? p[k] + pdir * tr * sd : 0; }
        pend = false;
        if (pos.dir && k > 0) {                      // later prints of the bar: stop first, then target
          pos.mae = std::min(pos.mae, pos.dir * (p[k] - pos.e));
          const bool hs = pos.dir > 0 ? p[k] <= pos.stop : p[k] >= pos.stop, ht = pos.tgt > 0 && (pos.dir > 0 ? p[k] >= pos.tgt : p[k] <= pos.tgt);
          if (hs) close_pos(pos.stop, s.t[i], "stop"); else if (ht) close_pos(pos.tgt, s.t[i], "target");
        }
      }
      st.check_eod(wm / 60, wm % 60);                 // the executor runs the end-of-window check every minute
      if (flat_now) { flat_now = false; if (pos.dir) close_pos(c, s.t[i], "eod"); }
    }
    if (pos.dir) close_pos(s.c[d.b1 - 1], 0, "session_end");
  }
}
