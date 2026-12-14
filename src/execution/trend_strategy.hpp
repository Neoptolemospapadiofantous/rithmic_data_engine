#pragma once
/*  ═══════════════════════════════════════════════════════════════════════════
    trend_strategy.hpp — configurable trend-following signal generator.

    One engine ("trend"), two dozen entry modes, one shared exit manager (the
    paper broker's stop / break-even / trail from the OrbConfig risk knobs,
    plus optional flip / time-stop / session-end flattens emitted here).

    Modes (all decide on completed `tf_min`-minute bars, fill on the next tick):
      donchian        close above the highest high (below the lowest low) of the
                      last N completed bars
      ema_pullback    fast EMA > slow EMA and rising; a bar touched the fast EMA
                      within the last K bars; enter on a close above that bar's high
      vwap_trend      price above a rising session VWAP; enter on a bar that
                      touched VWAP and closed back above it
      vwap_level      the NY VWAP trend book (2026-10-30): trade the session VWAP's slope side, enter
                      on a wick / wick-break / leave / EMA 7-9 cross at VWAP or the ±1 SD band, level
                      stop, hold to win_end; a day cap lives in the risk config (daily_profit_cap /
                      daily_loss_flatten). See TrendConfig::vl_cells
      opening_drive   direction of the first D minutes after 09:30 (net move ≥
                      k·ATR); enter on the first pullback bar in that direction
                      inside an entry window (drive_day_atr: k × the prior-day
                      ATR14 instead of the bar ATR; drive_market: enter at the
                      close of the bar that decides the drive, no pullback)
      gap_go          open gap vs prior RTH close ≥ G pts; after W minutes, if the
                      gap is less than half filled, go with the gap
      pdhl_breakout   close through the prior-day (or overnight) high/low with
                      bar volume ≥ m × average
      squeeze         Bollinger inside Keltner for S bars, then a close outside
                      the Bollinger band
      supertrend      ATR-band trend flip (exit on the opposite flip if enabled)
      nr7             narrowest range of the last N bars, then a break of that bar
      rs_continuation NQ outperforms the ES reference over L minutes by ≥ R bp
                      while its own trend is up (mirror for shorts)
      tod_momentum    at a clock time, continuation of the prior L-minute move
                      when it is ≥ k·ATR
      ema_ribbon      three stacked EMAs (fast>mid>slow, or the mirror) confirm a
                      strong trend; enter on a pullback to the mid EMA that closes
                      back through the pullback bar's extreme; flips out if the
                      stack unstacks
      thrust_fade     a run of consecutive same-direction bars covering ≥ k·ATR
                      (a parabolic thrust) followed by a bar that fails to extend
                      and retraces back through it → fade the exhaustion, target
                      k·ATR back toward the entry

    Added 2026-10-01 (fleet expansion, founder: "new strategy types"):
      level_fade      a bar that trades through the prior-day (or overnight) high/low
                      and closes back inside fades the failed break
      vwap_reclaim    after N tf closes on one side of the session VWAP, a close
                      back across it enters in the reclaim direction
      range_break     the high/low of any clock window (e.g. the Asia 20:00-02:00
                      range), broken inside a later entry window (London, US open)

    Pure signal generator: no I/O beyond LOG. Mirrors OrbStrategy's host contract
    (set_signal_callback / on_tick / check_eod / reset_session / halt / notify).
    Prior-day levels come from bars the engine itself has seen, so modes that need
    yesterday stay silent on their first day — by design, never fabricated.
    ═══════════════════════════════════════════════════════════════════════════ */

#include "orb_config.hpp"
#include "orb_strategy.hpp"   // OrbTick, OrbSignal, us_et_offset
#include "log.hpp"
#include "take_skip.hpp"   // the take / skip model (ts_model), 2026-11-01

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <sys/stat.h>
#include <cstdlib>
#include <ctime>
#include <deque>
#include <functional>
#include <limits>
#include <map>
#include <string>
#include <vector>

struct TrendConfig {
    std::string mode = "donchian";
    int  tf_min = 5;
    int  win_start = 930, win_end = 1555;   // ET HHMM: entries allowed [start, end); flatten at end. start > end = wraps midnight (e.g. 2000-0230)
    // Which stretch of the day VWAP / cumulative delta / the "session open" (drive, gap,
    // trend_day) anchor to: "rth" 09:30-16:00, "globex" 18:00→17:00, "window" = win_start..win_end.
    std::string session = "rth";
    bool allow_longs = true, allow_shorts = true;
    bool exit_on_flip = true;               // supertrend / ema modes: opposite signal closes the trade
    int  time_stop_min = 0;                 // 0 = none
    int  atr_len = 14;
    // donchian
    int donchian_n = 20;
    // ema_pullback
    int ema_fast = 9, ema_slow = 21; double pullback_tol_atr = 0.5; int pullback_lookback = 3;
    // vwap_trend
    int vwap_slope_bars = 5; double vwap_tol_atr = 0.3;
    // vwap_level (2026-10-30, the NY VWAP trend book — research/programs/ny_e2e.cpp generates the candidates, ny_e2e.py selects them
    // walk-forward by year: hold-to-close with the +150/−150 day cap +3.9 NQ pts/session 2015-26 out of sample, 2025-26 +3.1; controls
    // on those trades, before cost: same +4.9 / opposite direction +1.3 / random minute after the signal +3.4 / random other day +1.8).
    // Trend side (G0): the session VWAP's slope over the last min(30, minutes since the open) minutes, in VWAP SDs, beyond
    // vl_slope_sd. G1 (10:01 on): G0 and the 10:00 path — |10:00 close − 09:30 open| / the 09:30-10:00 range ≥ vl_path_min — on the
    // side of the open gap (|open − prior RTH close| ≥ vl_gap_min_atr × the prior-day ATR). Levels = VWAP and the ±1 SD band on the
    // trend side. Entries, all on closed 1-minute bars:
    //   EW  wick: the bar pokes through the level, closes back on the trend side, wick ≥ half the bar → market at the close
    //   EB  the same wick taken on a stop 1 tick past the wick bar's extreme within the next 3 bars (cancelled if the wick's low /
    //       high gives way first) — filled on the tick that crosses it
    //   EL  leave: the level was touched (±0.1 SD) within the last 10 bars, this close is vl_leave_sd beyond it (the prior close was
    //       not) and EMA 7 is on the trend side of EMA 9
    //   EC  EMA 7 crosses EMA 9 in the trend direction with the close on VWAP's side (no level)
    // Stop = the level ∓ vl_stop_sd × SD, at least vl_stop_min pts (EC: vl_ec_stop_atr × the prior-day ATR × vl_stop_sd / 0.5), handed
    // to the host as the per-trade distance (take_stop_dist). Exit = hold to win_end (the host flattens). vl_cells picks which
    // entries trade in which slot under which gate: "<slot>:<gate>:<entries>;…", slot = HHMM the slot starts (0935 = 09:35-10:00 ·
    // 1000 · 1030 · 1100 = 11:00-12:00 · 1200 = 12:00-15:40); the default is the walk-forward's selection on all years ≤ 2026 for the
    // hold exit (the 11:00 cells it picked with a 1R / EMA-9 exit are left out — one exit live). EMAs restart at the open.
    std::string vl_cells = "0935:G0:EW,EB;1000:G1:EB,EC,EL,EW;1030:G1:EB,EC,EW";
    double vl_slope_sd = 0.2, vl_path_min = 0.55, vl_gap_min_atr = 0.1, vl_stop_sd = 0.5, vl_stop_min = 2.0, vl_ec_stop_atr = 0.10;
    double vl_leave_sd = 0.25, vl_tick = 0.25; int vl_ema_fast = 7, vl_ema_slow = 9;
    // opening_drive
    int drive_minutes = 30; double drive_min_atr = 1.0; int drive_entry_from = 1000, drive_entry_to = 1130;
    bool drive_day_atr = false, drive_market = false;   // 2026-10-13 strong-open test (prop research)
    // E1 strong open (2026-10-14, validated 2010–26: PF 1.33, +0.05 ATR/trade net). drive_score_min > 0 needs that
    // many of 4 confirmations in the drive direction: 09:30 open vs prior RTH close (gap), 09:30 open vs the 18:00
    // overnight open, drive close in the outer quarter of the drive window's range, |move| > drive_score_big × ATR.
    // drive_score_units: entry size = score − 1 units (last_units(); the executor caps with qty_max).
    // drive_stop_atr > 0: this trade's stop distance = x × the drive ATR (take_stop_dist(); the take-profit becomes
    // tp_r × that distance) instead of the config's flat sl_points.
    int drive_score_min = 0; double drive_score_big = 0.35; bool drive_score_units = false; double drive_stop_atr = 0.0;
    // Late strong open (research r1, 2026-10-15: +92 trades/yr on days the main decision did not fire, 0.10R net, all
    // eras; weekly P&L uncorrelated with the main one). drive_late_count > 0: when the main decision gave no direction,
    // re-check at drive_late_minutes, + drive_late_step, … (drive_late_count checks) after the open; the first check
    // where |price − 09:30 open| ≥ drive_late_min_atr × ATR enters at market (drive_stop_atr / tp_r as the main one).
    // drive_late_only: the main decision is only the skip test — never traded (late trades alone, for paper).
    // drive_late_last_min_atr ≥ 0 replaces drive_late_min_atr on the LAST late check (0 = follow any move — the
    // "every day" cascade: 09:50 k.25 → 10:30/11:00/11:30 k.3 → 12:00 any; research 2026-10-15, PF 1.16, 249 tr/yr);
    // < 0 = same threshold as the other late checks.
    int drive_late_count = 0, drive_late_minutes = 60, drive_late_step = 30; double drive_late_min_atr = 0.3;
    double drive_late_last_min_atr = -1.0;
    bool drive_late_only = false;
    // Thesis exits (2026-10-16, edge_lab exits on the cascade, research/README.md): drive_exit_vwap — a completed
    // 5-minute bar (from the entry's bucket on) closing back through the RTH VWAP closes the trade; drive_exit_stall_min
    // > 0 — that many minutes after the entry, a trade whose best excursion is < drive_exit_stall_r × its stop distance
    // is closed. The broker's stop and target stay. Walk-forward on the cascade 2010–26: +5.6 vs +4.8 pts/trade,
    // drawdown −27 %, beats a path-blind random-time exit in 100 % of 200 seeds.
    bool drive_exit_vwap = false; int drive_exit_stall_min = 0; double drive_exit_stall_r = 0.5;
    // Context conditions on the drive entries (2026-10-16 forward tests, research/preregistered/2026-10-16_new_angles.md;
    // paper only): drive_gap_agree > 0 — enter only when the overnight gap (09:30 open − prior RTH close) points the same
    // way by ≥ that many day ATRs; drive_prev_extreme > 0 — skip an entry when yesterday closed at its extreme in the
    // trade's direction (IBS ≥ x for a long, ≤ 1 − x for a short). A main-decision entry that fails them leaves the late
    // re-checks armed, as edge_lab's specs do (the condition applies to every check).
    double drive_gap_agree = 0.0, drive_prev_extreme = 0.0;
    // Liquidity sweeps / breaks with order flow (2026-10-16 forward tests of edge_lab's two closest near-misses,
    // research/preregistered/2026-10-16_liquidity_boxes_all.md). Run on 5-minute bars (tf_min 5); one trade a day;
    // stop lf_stop_atr × the prior-day ATR (the broker's tp_r × that is the target). No aggressor data that day → no trade.
    //   asia_sweep:  a 5-minute bar starting 03:00–11:25 trades through the Asia range (20:00–03:00) high with aggressor
    //                delta ≥ +lf_delta_min × its volume and closes back inside → SHORT (mirror at the low → LONG)
    //   round_break: the first 5-minute close (bars starting 09:30–11:55) beyond the round_step band around the 09:30
    //                open (previous 5-minute close inside) with delta in the break's direction ≥ lf_delta_min × volume
    double lf_delta_min = 0.05, lf_stop_atr = 0.25, round_step = 100.0;
    // gap_or_retest (2026-10-17, research/preregistered/2026-10-17_direction_sources.md, edge_lab gap_or_retest: PASS +9.0 pts/trade
    // 2010-24, holdout 2025+ +7.2): the overnight gap sets the side when |gap| ≥ gr_gap_min_atr × day ATR; then the first
    // 5-minute bar (starting 09:45–13:55) that touches the 15-minute opening range edge on that side and closes beyond it enters
    // (long: low ≤ OR high, close > OR high; short mirrored). tf_min 5, one trade a day, stop lf_stop_atr × day ATR, target tp_r.
    double gr_gap_min_atr = 0.1;
    // gr_last_entry (2026-11-01, edge_lab gor_early PASS +8.5 pts/trade vs gor_late +3.9 FAIL at controls): the last 5-minute bar
    // START (ET HHMM) that may take the retest; 1355 = the original 09:45–13:55 scan, 1125 = retests completed by 11:30 only.
    int gr_last_entry = 1355;
    // gr_skip_rollwin (2026-11-02): no gap retest in the quarterly roll window (roll Thursday −3 … +6 days) — the research spec's
    // `!rollwin`. Off by default so the existing gap_or_retest configs and paper ids keep their behaviour.
    bool gr_skip_rollwin = false;
    // sess_cont (2026-11-01, edge_lab eu_close_cont PASS +5.2 pts/trade 2010-24, 2025-26 +23 on 140; VIX-fall +11.5 vs VIX-rise −1.5):
    // at the 1-minute bar closing at sc_at (ET HHMM; 1130 = the European cash close) go with the move since the 09:30 open when
    // |close − open| ≥ sc_min_atr × day ATR; stop sc_stop_atr × day ATR; no target (tp_r 0); flat at eod_flatten. tf_min 1, one
    // decision a day. conv_size / vix_size_* apply through conviction_ok.
    int sc_at = 1130; double sc_min_atr = 0.3, sc_stop_atr = 0.3;
    // ts_model (2026-11-01): path of a take / skip model file (src/execution/take_skip.hpp; written by `edge_lab meta --features … --export`).
    // gap_or_retest computes the model's features at the retest bar and skips the day when the predicted result is ≤ 0
    // (research: +16.4 vs +11.0 pts/trade on 676 of 999 signals 2015-24, every gate passed on the live feature set). Empty = off;
    // a file that fails to load is logged and ignored (fail-open).
    std::string ts_model;
    // gap_or_retest_eff (2026-10-28, edge_lab PASS +11.2 pts/trade, PF 1.61, 12/14 years): the retest bar is taken only when the
    // session is efficient so far — |bar open − 09:30 open| / (RTH high − low so far) ≥ gr_min_eff (0 = off).
    double gr_min_eff = 0.0;
    // gr_path_n / gr_path_min (2026-11-24, research/preregistered/2026-11-24_path_winrate.md P2 + 2026-11-24_gor_trail_drawdown.md T2):
    // the retest is SKIPPED (the day is spent) when the signed efficiency of the last gr_path_n one-minute closes before the entry —
    // (last − first close) × side ÷ Σ|Δclose| — is ≤ gr_path_min; fewer than 10 closes in the window = no value = the trade is kept.
    // gr_path_n 0 = off. gr_trail_r > 0: once the best price since the entry is ≥ gr_trail_r × R in favour, the stop trails
    // gr_trail_r × R behind it, ratcheted at each completed 1-minute bar after the signal bar (never loosens); the target stays.
    // The host reads gr_trail_stop() (NaN until the trail is armed → the normal bracket).
    int gr_path_n = 0; double gr_path_min = 0.14, gr_trail_r = 0.0;
    // Order-flow agreement (2026-10-17, research/preregistered/2026-10-17_tests_c_d_e.md, test D: cascade +18.5 vs +15.0 pts/trade on the
    // same 2023–26 days): an entry is taken only when the RTH cumulative aggressor delta points the trade's way (no data → no trade).
    bool drive_flow_agree = false, gr_flow_agree = false;
    // box_go (2026-10-17, research/preregistered/2026-10-17_break_box.md, edge_lab bb_on_gap: PASS +7.3 pts/trade, holdout +8.0 on 22):
    // the gap sets the side (|gap| ≥ bg_gap_min_atr × day ATR); a 5-minute bar breaks the overnight high (low) — opens at/inside it,
    // closes beyond —; the next bar stays entirely beyond it with a range ≤ bg_box_ratio × the break bar's (the box); the bar after
    // closes beyond the box → enter. Stop: the other side of the box + 1 tick (≥ 0.05 ATR); target tp_r; one trade a day; tf_min 5.
    double bg_gap_min_atr = 0.1, bg_box_ratio = 0.75;
    // mom_dir (2026-10-17, research/preregistered/2026-10-17_mtf_1m_dir_5m_entry.md, forward-paper candidate): direction = the last
    // mom_window one-minute moves when they went one way fairly straight (|net| / Σ|moves| ≥ mom_eff); at each 5-minute close
    // (09:45–13:55) with price on that side of VWAP and the 09:30 open → enter (mom_entry_ema: only when that 5-minute bar came
    // within mom_ema_tol_atr × ATR of the 5-minute EMA(mom_ema_len) and closed back on the trade side). tf_min 1, stop
    // mom_stop_atr × day ATR, break-even via the broker's be_r, ≤ max_daily_trades, done for the day after a losing trade
    // (mom_stop_after_loss; the host reports the closed trade's P&L through notify_trade_filled).
    int mom_window = 30, mom_ema_len = 20; double mom_eff = 0.3, mom_ema_tol_atr = 0.03, mom_stop_atr = 0.25;
    bool mom_entry_ema = false, mom_stop_after_loss = true;
    // mom_entry (2026-10-17, research/preregistered/2026-10-17_momentum_entries.md): "any" (default; "ema" when mom_entry_ema),
    // "ema", "vwap" (the 5-min bar came within mom_vwap_tol_atr × ATR of VWAP and closed back), "dip" (the bar's low / high pulled
    // back ≥ mom_dip_atr × ATR from the last 30 minutes' extreme and it closed beyond the previous 5-min close)
    std::string mom_entry; double mom_vwap_tol_atr = 0.05, mom_dip_atr = 0.1; int mom_last_entry = 1355;   // last 5-min close (HHMM) that may enter
    // mom_need_plan (2026-10-17, research/preregistered/2026-10-17_momentum_addons.md): enter only when the plan's direction is already
    // set and agrees — the first of the cascade checks (09:50 ≥ 0.25 ATR from the 09:30 open, 10:30 / 11:00 / 11:30 ≥ 0.30 ATR) and the
    // gap retest (|gap| ≥ 0.1 ATR; a 5-min bar from 09:45 touching the 15-min opening-range edge on the gap side and closing beyond it)
    bool mom_need_plan = false;
    // path_dir (2026-10-18, research/preregistered/2026-10-18_path_direction_map.md, edge_lab pdm_gap_confirm / pdm_mom_confirm:
    // confirmed 2019-24 +28.3 / +22.2 pts/trade, holdout 2025+ +919 / +2,448 pts): at the 1-minute close ending pd_at (HHMM) the day
    // direction is read from pd_source — "gap": the overnight gap side when |gap| ≥ pd_gap_min_atr × day ATR; "mom": the last
    // pd_mom_window one-minute moves with efficiency ≥ pd_mom_eff and price on that side of VWAP —; the trade is taken only when the
    // path since 09:30 is straight (|close − 09:30 open| / max(RTH high − low, 1) ≥ pd_min_eff) and price is on the direction's side
    // of the 09:30 open. One trade a day (tf_min 1), stop pd_stop_atr × day ATR, target tp_r. The edge_lab rule also skips the roll
    // window for the gap source; this mode does not know the roll calendar.
    // pd_source "both" (2026-11-01, live 25K plan, research/programs/out/payout_hw: the gap and momentum sides fire at the same
    // 10:00 close in the same direction on ~27 % of their days — the payout sim's best series takes BOTH, i.e. double size on
    // those days): one entry when either side qualifies; pd_unit_qty > 0 sizes it pd_unit_qty × the number of agreeing sides
    // through last_units() (the executor caps with qty_max; 0 = config qty, unchanged behaviour).
    // pd_presence_qty / pd_presence_pts (2026-11-01, founder: "it has to be at least one trade a day"): when the 10:00 look finds
    // NO path_dir trade, take a small PRESENCE trade at that same close instead — pd_presence_qty contracts in the direction of the
    // move since 09:30 (long on a flat open), stop AND target pd_presence_pts points (1:1). No edge (2020-26: −4.0 pts/trade after the
    // live 3.5-pt cost, win 47 % at 10 pts); it exists only so every session has a trade. 0 = off (unchanged behaviour).
    // pd_vband_sd (2026-11-01, edge_lab if_mom_vband_confirm f=3 / if_mom_vband_05r, win 81 % at 0.5R): the entry also needs the
    // decision close more than pd_vband_sd × the session VWAP's volume-weighted SD beyond VWAP on the trade's side. 0 = off.
    double pd_vband_sd = 0.0;
    // pd_skip_rollwin (2026-11-01, go-live prep): no GAP side in the quarterly roll window — roll Thursday (8 days before the third
    // Friday of Mar / Jun / Sep / Dec) − 3 … + 6 calendar days, the research convention (pdm_gap_confirm `!rollwin`): around the roll
    // yesterday's close and today's open can come from different contracts, so the "gap" is a contract jump. The momentum side is
    // unaffected (its research has no roll filter). Default ON so paper and live match the research they were validated on.
    bool pd_skip_rollwin = true;
    int pd_presence_qty = 0; double pd_presence_pts = 10.0;
    // flag5 (2026-11-02, research/ideas/flag5_trend.json, founder: "add monday long and flag5 as dry runs"): on 5-minute bars
    // (tf_min 5, the 09:30 grid, overnight bars included for the lookback), at each bar close from f5_from to f5_to ET: a pole
    // close(7 bars ago) − close(13 bars ago) ≥ f5_m × day ATR, a flag (bars 2-6 back) whose high − low ≤ f5_flag_ratio × pole,
    // and the just-closed bar breaking beyond the flag — WITH the day: price beyond the 09:30 open and VWAP and
    // |close − open| / RTH range ≥ f5_min_eff. Shorts mirrored. Stop = the far side of the flag + 1 tick (per trade), target
    // tp_r × that, max_daily_trades a day (research: 2), no trade in the quarterly roll window. Walk-forward 2011-26: 519 trades,
    // +7.2 pts/trade, PF 1.45; readiness NOT READY (sealed holdout 2025-26 −7 pts/trade) — dry run / paper only.
    double f5_m = 0.1, f5_flag_ratio = 0.6, f5_min_eff = 0.55; int f5_from = 945, f5_to = 1500;
    // 2026-11-11 (founder: "build the 7 missing legs" — research/preregistered/2026-11-11_path_to_300.md). All three run on tf_min 1
    // and build their own 5-minute bars on the 09:30 grid where the spec needs them; one-a-day limits come from max_daily_trades.
    // gap_breakout (research/ideas/gap_breakout.json): gap side when |09:30 open − prior close| ≥ gb_gap_min_atr × day ATR; at each
    // 5-minute decision from gb_from to gb_to (ET HHMM, the decision = the bar's end) the just-completed 5-minute bar closes beyond the
    // RTH high (low) of every bar BEFORE it → enter on the gap side; stop gb_stop_atr × day ATR, target tp_r; no trade in the roll window.
    double gb_gap_min_atr = 0.1, gb_stop_atr = 0.25; int gb_from = 935, gb_to = 1400;
    // bdh (research/ideas/bdh_opt.json, walk-forward pick g 0.05 k 1 rr 2 s 1 t0 585): gap ≥ bdh_gap_min_atr × day ATR; the 15-minute
    // opening range (bars 09:30-09:44); at each 1-minute decision from bdh_from to bdh_to the last 1-minute close beyond the range on
    // the gap side enters; stop = the FAR side of the range (bdh_far_stop) or the range midpoint; target tp_r; no roll window.
    double bdh_gap_min_atr = 0.05; int bdh_from = 945, bdh_to = 1100; bool bdh_far_stop = true;
    // mom_pullback (research/ideas/mom_scan_3_pb.json, pick N 30 e 0.2 stopk 0.35): at each 5-minute decision from mpb_from to mpb_to
    // the last mpb_n one-minute closes (all hours) move in one direction with efficiency |net| / path ≥ mpb_er, price is beyond VWAP and
    // the 09:30 open in that direction, and the just-completed 5-minute bar dipped to VWAP ± mpb_near_atr × day ATR and closed back
    // beyond VWAP → enter with the momentum; stop mpb_stop_atr × day ATR, target tp_r; research max 3 a day, one at a time.
    int mpb_n = 30; double mpb_er = 0.2, mpb_stop_atr = 0.35, mpb_near_atr = 0.05; int mpb_from = 945, mpb_to = 1355;
    // multi (2026-11-02, founder: "build and validate everything" — the evaluation runs the 10:00 pair + weak-day long + cascade on
    // ONE account, the funded account the pair alone): mode "multi" runs every mode in `modes` (comma list, priority order) on each
    // 1-minute bar, ONE position at a time (the shared in_position gate), each mode's own size for the current `multi_phase`
    // ("eval" | "funded"; keys multi_qty_eval_<mode> / multi_qty_funded_<mode>, 0 = off in that phase), its own R target
    // (multi_tp_r_<mode>; 0 = none, absent = the config's tp_r) and a fallback stop in points when the mode sends none
    // (multi_stop_<mode>; hold has no stop). All of a mode's own keys (pd_*, drive_*, hold_*) are read as usual. Allowed modes:
    // path_dir, opening_drive, hold (all 1-minute; parity-checked against edge_lab) and gap_or_retest (its 5-minute bars are built
    // from the 1-minute stream inside multi; added 2026-11-02 for the FUNDED phase: the gap retest at 0.75R reaches the first payout
    // in a median 1.6 months vs 2.1 for the pair — research/README.md 2026-11-02). Research: research/README.md 2026-11-02.
    std::vector<std::string> multi_modes; std::string multi_phase = "eval";
    std::map<std::string, int> multi_qty_eval, multi_qty_funded; std::map<std::string, double> multi_tp_r, multi_stop;
    int multi_qty(const std::string& m) const {
        const auto& q = multi_phase == "funded" ? multi_qty_funded : multi_qty_eval; auto it = q.find(m); return it == q.end() ? 0 : it->second; }
    double multi_tp_r_for(const std::string& m) const { auto it = multi_tp_r.find(m); return it == multi_tp_r.end() ? -1.0 : it->second; }
    double multi_stop_for(const std::string& m) const { auto it = multi_stop.find(m); return it == multi_stop.end() ? 0.0 : it->second; }
    // multi_atr_ref (2026-11-02, founder: "build the volatility sizing"): > 0 → each mode's size is set at a day ATR of
    // multi_atr_ref points and scaled by multi_atr_ref / today's day ATR, rounded to the nearest contract, at least 1 — so a trade
    // risks about the same dollars on a wild day as on a calm one (every mode's stop is a fixed fraction of the day ATR). The
    // 25K account sims assume exactly this; with fixed contracts the plan pays later (median 2.0 vs 1.8 months, research/README.md
    // 2026-11-02). 0 = fixed contracts. The order manager still caps at qty_max.
    double multi_atr_ref = 0.0;
    int multi_units(const std::string& m, double day_atr) const {
        const int q = multi_qty(m);
        if (q <= 0 || !(multi_atr_ref > 0.0) || !(day_atr > 0.0)) return q;
        return std::max(1, (int)std::lround(q * multi_atr_ref / day_atr));
    }
    // "" when the multi setup is usable, else the reason (checked by the executor and the paper runner at startup).
    std::string multi_error() const {
        if (mode != "multi") return "";
        if (multi_modes.empty()) return "mode multi needs \"modes\"";
        if (multi_phase != "eval" && multi_phase != "funded") return "multi_phase must be eval or funded";
        if (tf_min != 1) return "mode multi needs tf_min 1 (it runs on 1-minute bars; gap_or_retest builds its own 5-minute bars)";
        int on = 0;
        for (const auto& m : multi_modes) {
            if (m != "path_dir" && m != "opening_drive" && m != "hold" && m != "gap_or_retest")
                return "multi: mode '" + m + "' is not allowed (path_dir, opening_drive, hold, gap_or_retest)";
            if (m == "gap_or_retest" && (conv_size || !ts_model.empty()))
                return "multi: gap_or_retest runs as researched — no conv_size / ts_model inside multi";
            if (multi_qty(m) < 0) return "multi: negative size for " + m;
            on += multi_qty(m) > 0;
            if (m == "hold" && multi_qty(m) > 0 && !(multi_stop_for(m) > 0.0)) return "multi: hold sends no stop — set multi_stop_hold";
        }
        if (on == 0) return "multi: every mode has size 0 in phase " + multi_phase;
        if (multi_atr_ref < 0.0) return "multi: multi_atr_ref must be ≥ 0 (0 = fixed contracts)";
        if (hold_days > 1 || hold_exit_ibs_min > 0.0 || hold_exit_up_close) return "multi: multi-session holds are not allowed";
        return "";
    }
    std::string pd_source = "gap"; int pd_at = 1000, pd_mom_window = 45, pd_unit_qty = 0;
    double pd_min_eff = 0.55, pd_gap_min_atr = 0.1, pd_mom_eff = 0.3, pd_stop_atr = 0.25;
    // flag_take (2026-10-20, founder: "build the sig_flag_take signal"; research/programs/flag_take_opt.cpp, validated against the
    // dashboard /flags page by scripts/flag_parity.sh): the /flags page's TAKE flag, BULL only, on an ft_tf-minute chart built from
    // 09:30 (not the engine's tf grid — 4m bars would be off the research grid). Flag = pole top with 2 bars of no new high, pole =
    // lowest low of the 2-15 bars before it, >= 4x the session's average chart bar, pullback 15-50 %, registered at the 2nd flag bar's
    // close 09:45-14:00 with the session context (above the 09:30 open and VWAP, straightness from the open >= 0.55); TAKE (ft_take)
    // = also 1st pullback since the low of day, pole broke a level (prior RTH high / low, overnight high / low, the 09:30-10:00 range
    // after 10:00, a round 100), gap up > 0.1 day ATR, pole >= 5x bar. Entry: the 2m trigger (a lower 2m high inside the flag, then a
    // 2m close above the previous 2m high, under the pole top) at that close, or the first tick above the pole top (a stop order),
    // whichever comes first; stop = the flag low so far − 1 tick (absolute, take_stop_hint); target = pole top + pole (absolute,
    // take_target_px — PAPER ONLY, the executor refuses this mode). Research: walk-forward +0.39 / +0.90 / +0.39R (2013-18 / 2019-24 /
    // 2025-26), ≈ 12-13 a year per chart. Use tf_min 1, sl_points well above any flag stop, no trail, flat 15:55.
    int ft_tf = 5; bool ft_take = true;
    // 2026-10-22 flag tilts (paper only, research flag_rank.cpp / layer5.txt): ft_min_pole_atr = arm only a flag whose pole is at least
    // this × the prior-day ATR (0 = off; the 3m standing rule uses 0.4); ft_flow_max = arm only when the aggressor-BUY share of the
    // flag bars' volume is at most this (0 = off; 0.5 = the pullback is majority counter-flow, +0.39R vs +0.03R on 2023-26 3m flags)
    double ft_min_pole_atr = 0.0, ft_flow_max = 0.0;
    // ft_vwap_slope_sd (2026-11-01, edge_lab fr_vwd: the only flag confluence that held in 2025-26, +9.3 → +29.3 pts/trade): arm a
    // flag only when the RTH VWAP has risen over the last 30 minutes by at least this × its standard deviation (0 = off).
    double ft_vwap_slope_sd = 0.0;
    // wick_flag (2026-11-04, founder: "we will run the flags"; docs/flags_playbook.md, research/programs/flag_wickentry.cpp entry W2 +
    // exit "measured move", research/preregistered/2026-11-04_flags_green_stop.md): structural flags on every chart in wf_tfs (minutes,
    // comma list), BOTH sides, in the session direction on a straight path (price vs the 09:30 open, the session VWAP, |move| ÷ range
    // ≥ 0.55). Pole 3-15 bars ≥ 4 × the session's average bar on that chart with ≥ 60 % of its bars with the move; flag 2-12 bars, no
    // new extreme, pullback 15-50 % of the pole, range ≤ half the pole; the wick candle = the latest flag bar with a wick against the
    // trade ≥ half its range and the close in its trade-side half. Entry = a stop order 1 tick past the wick candle, valid 2 chart bars,
    // cancelled when the wick's extreme trades first; stop 1 tick past the wick; target = entry ± the pole (handed to the host as an
    // absolute target for paper and as an R multiple for live). Entries from session minute wf_from to wf_to (minutes after 09:30; 15 / 90
    // = 09:45-11:00), ≤ 5 flags per chart a day, one position at a time over all charts. wf_green_stop: no new entry once the day's
    // closed trades are net positive (needs the host's per-trade P&L).
    // wf_risk_usd (> 0, 2026-11-04 side-by-side test): size each flag to this $ risk at its own stop — contracts = round(wf_risk_usd ÷
    // (stop distance × point_value)), 1 … qty_max (0 = the config qty for every flag).
    // wf_first_pb (2026-11-04 forward variants, research/preregistered/2026-11-04_wick_flag_variants.md): take only the FIRST flag of
    // the leg on that chart — no earlier flag of the same side registered since the session's low (bull) / high (bear) on that chart.
    std::string wf_tfs = "1,2,3,4,5"; int wf_from = 15, wf_to = 90; bool wf_green_stop = true; double wf_risk_usd = 0.0;
    bool wf_first_pb = false;
    // wf_gap (2026-11-04, research/preregistered/2026-11-04_flag_confluence_context.md — the one market confluence that passed): take a
    // flag only on the side of the morning gap (09:30 open vs the prior full RTH session's close; no prior session → no flag).
    bool wf_gap = false;
    // wf_tgt_k (2026-11-05, research/preregistered/2026-11-05_flag_pbo.md): target = entry ± k × the pole (1.0 = the measured move)
    double wf_tgt_k = 1.0;
    // wf_sess_start / wf_sess_len (2026-11-09, research/preregistered/2026-11-09_flag_sessions.md): the flag rule's own session — its open,
    // high-low and VWAP start at wf_sess_start (HHMM ET, may be an evening time; the session may run past midnight) and last wf_sess_len
    // minutes; wf_from / wf_to count from wf_sess_start. Defaults (930 / 390) = the NY session, byte-identical to before.
    // wf_trail_r (same date, 2026-11-09_flag_sessions_quick_exit.md): > 0 = no target; after every completed 1-minute bar the stop
    // ratchets to the best high (long) / low (short) since the entry − wf_trail_r × the initial risk (never loosens). Read by the host
    // through wf_trail_stop() (executor: OrderManager::check_external_stop, the path mtf_scalper uses).
    int wf_sess_start = 930, wf_sess_len = 390; double wf_trail_r = 0.0;
    // wf_skip_news (2026-11-05, research/preregistered/2026-11-05_flag_earnings_gaps.md — gap-side flags −0.27 R on mega-cap earnings
    // mornings vs +0.36 R on the others): path of a file of release times, one "YYYY-MM-DD HH:MM[,anything]" ET per line (# comments;
    // research/programs/inputs_earnings/megacap_earnings_edgar.txt, refreshed by scripts/earnings_refresh.sh). No flag on a session
    // reached by a release: accepted at or after the prior full RTH session's 16:00 and before this session's 09:30. Needs a prior
    // session (none → not applied). "" = off. Several files: comma-separated (2026-11-09: the earnings file + config/skip_days/cpi.txt —
    // flags lose on CPI mornings, research/programs/book_combo_t234.py T4); a missing / unreadable file is logged and skipped.
    std::string wf_skip_news;
    // wf_gap_max_file (2026-12-06, research/preregistered/2026-12-06_eval_from_962.md 1a — small-gap days AND not expiry week raise the
    // evaluation's pass rate; the expiry-week half is a wf_skip_news file, config/skip_days/opex_week.txt): path of a file with one
    // "YYYY-MM-DD,max_gap_pts" line per session (# comments; research/programs/gap_limit.py writes it before the open: the 250-session
    // median of |gap| ÷ ATR14 × the day's ATR14, both known at the prior close). Flags are taken only when |09:30 open − prior RTH
    // close| is BELOW that session's number. No line for the session, no prior session, or an unreadable file → no flags that session
    // (fail closed, logged). "" = off.
    std::string wf_gap_max_file;
    // wf_straight_file (2026-12-08, research/preregistered/2026-12-08_straight_size_eval.md arm B90 — founder's call on a test that FAILED
    // its bar on speed; a candidate, not a proven rule): path of a file with one "YYYY-MM-DD,min_straight" line per session
    // (research/programs/straight_limit.py: the 75th percentile of the last 250 flags' values). A flag is taken only when the path of the
    // last wf_straight_bars completed 1-minute closes before it, dir × (last − first) ÷ Σ|close-to-close|, is ABOVE that number; any
    // other flag is skipped and uses one of the day's flags, like wf_max_stop_pts. No line for the session, an unreadable file or too
    // few bars = the flag is skipped (fail closed). "" = off.
    std::string wf_straight_file; int wf_straight_bars = 90;
    // wf_ahead_file (2026-12-14, research/preregistered/2026-12-14_flag_three_leads.md lead C — DRY comparison only, the lead is not
    // proven): lines `YYYY-MM-DD,level,band_pts` (scripts/onval_refresh.sh writes the overnight value-area low and 0.15 × ATR14). A flag
    // whose entry has that level AHEAD of it within the band — 0 < dir × (level − entry) ≤ band — is skipped and uses one of the day's
    // flags, like wf_max_stop_pts. No line for the session or an unreadable file = no skip (logged once a session). "" = off.
    std::string wf_ahead_file;
    // wf_max_stop_pts (> 0, 2026-11-29, research/preregistered/2026-11-29_lucid_eval_size.md arm E): a flag whose stop is further than this
    // many points from the entry is NOT taken (at 2 NQ a 31-pt stop is more than the Lucid Pro $1,200 daily limit). The skipped flag still
    // uses one of the day's max_daily_trades, as in the test (the list it was run on counted it). 0 = off.
    // wf_pass_usd (> 0, 2026-11-29, 2026-11-29_lucid_eval_pass_exit.md arm B): the evaluation's profit target in $. Each flag's target is
    // the NEARER of its own target and the price where closed profit + this trade reaches wf_pass_usd: entry ± (remaining $ ÷ ($ per point
    // × contracts) + wf_pass_pad_pts), rounded away from the entry to a tick. Remaining ≤ 0 → no new flags (the evaluation is passed).
    // Closed profit is seeded by the host (seed_pass_pnl) and updated on every close. 0 = off.
    double wf_max_stop_pts = 0.0, wf_pass_usd = 0.0, wf_pass_pad_pts = 0.5;
    // wf_entry (2026-11-06, research/preregistered/2026-11-06_flag_pullback_entry.md): "break" (default — the stop order past the wick
    // candle), "wickmid" (a LIMIT at the middle of the wick candle; stop and target unchanged) or "flagmid" (a LIMIT at the middle between
    // the pole extreme and the flag's extreme against the trade; stop 1 tick past that flag extreme). Limits live for the break order's
    // window and are cancelled when the break trigger trades first; the target stays at the break's price (trigger ± k × pole).
    std::string wf_entry = "break";
    // wf_trig_ticks (2026-11-06, research/preregistered/2026-11-06_flag_battery7.md): the break trigger sits this many ticks past the wick
    // candle (default 1). wf_confirm: after the trigger trades, enter at the close of that 1-minute bar only if it closes beyond the
    // trigger (else the flag is dropped); stop and target unchanged.
    int wf_trig_ticks = 1; bool wf_confirm = false;
    // wick_flag shape thresholds (2026-11-07 grid, defaults = the historical hard-coded values): pole ≥ wf_pole_x × the average
    // chart bar with ≥ wf_pole_up of its bars with the move, the pole's start ≤ wf_pole_bars bars back, flag ≤ wf_flag_bars bars,
    // pullback wf_pull_lo … wf_pull_hi × the pole, flag range ≤ wf_flag_range × the pole, wick ≥ wf_wick of its candle and the
    // close at ≥ wf_pos of it on the trade side; session straightness ≥ wf_straight.
    double wf_pole_x = 4.0, wf_pole_up = 0.6, wf_pull_lo = 0.15, wf_pull_hi = 0.50, wf_flag_range = 0.50, wf_wick = 0.5,
           wf_pos = 0.5, wf_straight = 0.55; int wf_pole_bars = 15, wf_flag_bars = 12;
    // noise_momentum (Zarattini/Aziz/Barbon 2024 noise-area intraday momentum; ledger L1, BK1): every nm_check_min minutes
    // after the RTH open, bands = max/min(09:30 open, prior RTH close) × (1 ± σ(m)), σ(m) = mean |close(m)/open − 1| at
    // that minute of the session over the last nm_days sessions. Flat: close above the upper band → long, below the
    // lower → short. Long exits when a check closes below max(upper band, VWAP) (short: above min(lower, VWAP)).
    // Needs nm_days completed sessions of 1m history before the first trade. tf_min must be 1.
    int nm_days = 14, nm_check_min = 30;
    // gap_go
    double gap_min_pts = 20.0; int gap_wait_min = 15; double gap_fill_frac = 0.5;
    // pdhl_breakout
    std::string level = "prior_day";        // prior_day | overnight
    double vol_mult = 1.5; int vol_avg_bars = 20;
    // squeeze
    int bb_len = 20; double bb_mult = 2.0; double kc_mult = 1.5; int squeeze_bars = 6;
    // supertrend
    int st_len = 10; double st_mult = 3.0;
    // nr7
    int nr_n = 7;
    // rs_continuation
    int rs_lookback_min = 15; double rs_min_bp = 5.0;
    // tod_momentum
    int tod_hhmm = 1000; int tod_lookback_min = 15; double tod_min_atr = 0.8; int tod_window_min = 30;
    // m1_10am_all (2026-10-28, edge_lab PASS +13.7 pts/trade, PF 1.66, 11/14 years): the lookback move must be EFFICIENT —
    // |net move| / Σ|1-minute changes| ≥ tod_min_er (0 = off) — and agree with the bar's side of the session VWAP
    // (tod_vwap_agree) and of the 09:30 open (tod_open_agree); tod_stop_atr > 0 sets this trade's stop to x × the prior-day
    // ATR (take_stop_dist(), the broker's tp_r × that is the target) instead of the config's flat sl_points.
    double tod_min_er = 0.0; bool tod_vwap_agree = false, tod_open_agree = false; double tod_stop_atr = 0.0;
    // ── families added 2026-09-21 ──
    // trend_day: recognise a trend day after td_check_min, then buy/sell every pullback to VWAP (or the fast EMA)
    int td_check_min = 60; double td_min_atr = 1.5; double td_vwap_frac = 0.8; std::string td_pullback = "vwap";  // vwap | ema
    // failed_breakout (turtle soup): a donchian_n break that closes back inside within fb_bars → fade it
    int fb_bars = 3;
    // keltner_ride: close outside ema20 ± kc_mult×ATR enters; close back through ema20 exits (exit_on_flip)
    // ichimoku: tenkan/kijun/senkou spans on the tf frame; kijun cross with close beyond the cloud
    int ichi_tenkan = 9, ichi_kijun = 26, ichi_senkou = 52;
    // roc_momentum: ROC over roc_bars ≥ roc_min_atr×ATR and a fresh roc_hi_bars high of that ROC
    int roc_bars = 12; double roc_min_atr = 2.0; int roc_hi_bars = 20;
    // delta_trend: price AND session cumulative delta both make a dt_bars high (divergence blocks)
    int dt_bars = 10;
    // ── families added 2026-09-28 (founder: "do all you said") ──
    // orb_retest: after a close beyond the first ort_minutes range, wait for the first pullback that touches
    // the broken edge (within ort_tol_atr×ATR) and closes back on the breakout side; one retest per break,
    // disarmed by a close back inside or after ort_max_bars.
    int ort_minutes = 5; double ort_tol_atr = 0.15; int ort_max_bars = 30;
    // gap_fade: |open − prior close| ≥ gf_min_pts; after gf_wait_min a bar closing back toward the prior close
    // fades the gap; the engine flattens ("gap_filled") once gf_fill_frac of the gap has closed.
    double gf_min_pts = 20.0; int gf_wait_min = 5; double gf_fill_frac = 0.8;
    // news_break: the nb_range_min-minute range from nb_hhmm (08:30 / 14:00 ET); first close beyond it
    // within nb_window_min enters; nb_event_only limits it to calendar days (host calls set_event_day).
    int nb_hhmm = 830; int nb_range_min = 5; int nb_window_min = 45; bool nb_event_only = false;
    // ib_break: first ib_minutes (initial balance) high/low; a close beyond enters; the engine flattens
    // ("ib_target") at ib_ext × the balance beyond the broken edge; ib_min_atr floors the balance size.
    int ib_minutes = 60; double ib_ext = 1.0; double ib_min_atr = 0.0;
    // hold (beta exposure, 2026-09-29): enter at hold_entry_hhmm in hold_dir, hold until the window end
    // (win_end = the exit time; the window may wrap midnight, so overnight holds work). Optional day
    // filters: hold_tom (turn of month: day ≥ 28 or ≤ 3), hold_pre_event (the day BEFORE a calendar
    // fomc/nfp — host calls set_event_next_day), hold_up_day (only when the session is up at entry).
    // The position survives the 18:00 ET session reset so the exit at win_end still fires.
    int hold_entry_hhmm = 1555; int hold_dir = 1; bool hold_tom = false, hold_pre_event = false, hold_up_day = false;
    bool hold_pre_event_fomc_only = false;   // hold_pre_event counts only FOMC decision days (the pre-FOMC drift; NFP eves are neutral, 2026-10-11)
    // hold_dow (2026-10-17 behaviour map, research/ideas/monday_long.json): enter only on that ET weekday of the entry bar,
    // 1 = Monday … 5 = Friday (0 = any day). monday_long = hold 09:30 → 15:55, hold_dow 1.
    int hold_dow = 0;
    // Fear-day filters (2026-10-11 research R9/R10: buying after a big down / wide down day held on NQ + ES 2010–2026),
    // all in prior-day ATR14 units (set_day_atr; no ATR or no prior RTH session → no entry): hold_prev_body_max
    // (prior RTH close − open ≤ value, e.g. −1.0; 0 = off), hold_prev_range_min (prior RTH range ≥ value, e.g. 1.5;
    // 0 = off), hold_prev_down (prior RTH close < open). hold_dip_atr > 0 turns the clock entry into a dip entry:
    // the first bar from hold_entry_hhmm to hold_dip_until whose low reaches the RTH open − hold_dip_atr × ATR.
    double hold_prev_body_max = 0.0, hold_prev_range_min = 0.0, hold_dip_atr = 0.0;
    bool hold_prev_down = false; int hold_dip_until = 1200;
    // hold_combo3 (2026-10-11, research ledger C1): one unit per daily signal that is on, entry when ≥ 1 —
    // (a) weak close: prior IBS ≤ combo_ibs OR prior close < the low of the session before, AND VIX ≥ combo_vix_min;
    // (b) big down day: prior body ≤ −1 ATR; (c) wide down day: prior range ≥ 1.5 ATR and closed down.
    // Replaces the other hold entry filters; units go to last_units() (the executor caps them with qty_max).
    bool hold_combo3 = false; double combo_ibs = 0.3, combo_vix_min = 20.0;
    // combo_stack false: enter at the config qty whatever the signal count (payout_sim, ledger P5: a fixed 2 MNQ on any
    // signal with a −$150 day stop is the best Select Daily 50K balance; 1–3 by count passes the evaluation half as often).
    bool combo_stack = true;
    // Daily-context entries + multi-day holds (2026-10-11 sweep: mean reversion after weakness held on NQ + ES
    // 2010–2026 in every formulation; shorts, events and spreads did not). Entry filters on the PRIOR RTH session
    // (the one that just closed at the 18:00 reset): hold_prev_ibs_max — close position in the day's range
    // (close − low) / (high − low) ≤ x (0 = off); hold_down_streak — ≥ k consecutive lower RTH closes (0 = off);
    // hold_rsi2_max — Wilder RSI(2) of RTH closes ≤ x (0 = off); hold_donchian — prior close beyond the highest
    // (long) / lowest (short) of the n RTH closes before it (0 = off); hold_above_sma — prior close above (long) /
    // below (short) the n-day SMA of RTH closes (0 = off). Exits: hold_days = sessions to hold (exit at the window
    // end of the Nth session; 1 = the classic one-session hold), evaluated once per session at the first
    // window-end minute together with hold_exit_ibs_min (exit when that session's RTH close sits ≥ x of its range,
    // 0 = off) and hold_exit_up_close (exit once a session closes above the prior session's close). PAPER ONLY
    // beyond one session: the live executor refuses hold_days > 1 (its EOD logic does not carry a position), and
    // the paper broker's own EOD must be switched off for such variants (eod_flatten_hour 24).
    double hold_prev_ibs_max = 0.0, hold_rsi2_max = 0.0, hold_exit_ibs_min = 0.0;
    int hold_down_streak = 0, hold_donchian = 0, hold_above_sma = 0, hold_days = 1; bool hold_exit_up_close = false;
    // hold_weak_any: the weakness filters above (IBS / streak / RSI(2) / fear body) combine with OR instead of AND —
    // "any sign of weakness". VIX regime gates (host calls set_vix from src/paper/vix_regime.hpp; unknown = no entry):
    // hold_vix_min (prior close ≥ x), hold_vix_rise_min (5-day change ≥ x, e.g. 0.10), hold_vix_pct_min (trailing
    // 252-day percentile ≥ x, e.g. 0.66); hold_vix_any = the set VIX conditions combine with OR, else AND. 0 = off.
    bool hold_weak_any = false, hold_vix_any = false; double hold_vix_min = 0.0, hold_vix_rise_min = 0.0, hold_vix_pct_min = 0.0;
    // hold_trend_fade (2026-10-15 book research, ledger BK1): the prior RTH session was a trend day — range ≥ htd_range_min
    // × day ATR, |close − open| ≥ htd_body_min × day ATR, close within htd_close_frac of the range's extreme in the body's
    // direction — so enter AGAINST it at hold_entry_hhmm (hold_dir is ignored). 2010–26: ~9/yr, PF 2.2, 13/16 years.
    bool hold_trend_fade = false; double htd_range_min = 1.8, htd_body_min = 1.0, htd_close_frac = 0.2;
    // Generic VIX entry gate for EVERY mode (can_enter): same semantics as hold_vix_* (0 = off; vix_any = OR). Research
    // 2026-10-11: the fear regime makes intraday breakouts "less losing", not winning — only gap_go turns mildly positive
    // (PF 1.31, 8/14 years) — so gate, do not expect a rescue.
    double vix_min = 0.0, vix_rise_min = 0.0, vix_pct_min = 0.0; bool vix_any = false;
    // vix_chg1_max < 0: enter only when the prior VIX close fell at least that much on the day (e.g. -0.03 = VIX down
    // ≥ 3 %). 2026-10-14: the order-flow ORB on those days PF 1.8-2.1 in both 2023-24 and 2025-26 (NY and Asia).
    double vix_chg1_max = 0.0;
    // skip_fomc_day: no entries on an FOMC decision day (host passes it via set_event_day's fomc flag, from the
    // calendar table). 2026-10-15: the every-day cascade on decision days PF 0.54 at real cost, t -3.8 (2010-26).
    bool skip_fomc_day = false;
    // Conviction stack (hold mode, 2026-10-11 — the payout-sim book): entry size in units = 1 + stack_wc_units when the
    // prior close sits ≤ stack_wc_ibs of its range + stack_vix_units when the VIX fear gate (stack_vix_*, OR) is on
    // + stack_both_units when both. All 0 = off → the executor uses its config qty. Read via last_units() right after
    // an entry signal; the executor caps it with OrbConfig::qty_max.
    int stack_wc_units = 0, stack_vix_units = 0, stack_both_units = 0;
    double stack_wc_ibs = 0.3, stack_vix_min = 0.0, stack_vix_rise_min = 0.0, stack_vix_pct_min = 0.0;
    // atr_break (2026-09-29): close beyond anchor ± ab_k × ATR enters, one per side per session.
    // ab_anchor = open (session open) | prev_close; ab_day_atr = use the prior-day ATR14 the host
    // provides (set_day_atr) instead of the tf-bar ATR.
    double ab_k = 1.0; std::string ab_anchor = "open"; bool ab_day_atr = true;
    // open_scalp (2026-12-09, research/preregistered/2026-12-09_open_scalp_limit.md — PAPER FORWARD TEST; the research verdict was
    // FAIL: +0.5..0.8 pts a trade, t 0.6, first half negative): LONG at a tf close inside the entry window when (close − EMA 20) >
    // os_trend_atr × ATR, the last 10 tf closes are straight (|net| ÷ path > os_eff), the close is above the anchor-session VWAP
    // + os_vwap_sd SD, and the bar's volume > os_rvol × its 20-bar average. Stop os_stop_atr × ATR; the target comes from tp_r,
    // the 30-minute exit from time_stop_min. Research used session "globex" (VWAP since 18:00), tf 1, window 09:30–10:00.
    double os_trend_atr = 1.0, os_eff = 0.6, os_vwap_sd = 1.0, os_rvol = 1.5, os_stop_atr = 1.5;
    // vprofile (2026-09-29): the PRIOR RTH session's volume profile (1-pt bins) → POC + value area
    // (vp_va_frac of volume around the POC). vp_style = break (close through VAH/VAL, one per side)
    // | fade (touch VAH/VAL within vp_tol_atr×ATR and close back inside → fade toward the POC;
    // the engine flattens at the POC, "vp_target").
    std::string vp_style = "break"; double vp_va_frac = 0.70; double vp_tol_atr = 0.15;
    // fib_pullback: retrace of the last fib_swing_bars impulse into [fib_lo, fib_hi], resume through the prior bar
    int fib_swing_bars = 20; double fib_lo = 0.382, fib_hi = 0.618;
    // vwap_fade (mean reversion): close ≥ mr_dev_atr×ATR from VWAP then a bar closing back toward it; target VWAP
    double mr_dev_atr = 2.0; double mr_target_atr = 0.2;
    // band_fade (mean reversion): close outside Bollinger(bb_len, bb_mult) then back inside; target the band mid
    // rsi2_pullback (Connors): RSI(rsi_len) ≤ rsi_buy (≥ rsi_sell) with close on the trend side of the slow EMA
    int rsi_len = 2; double rsi_buy = 10.0, rsi_sell = 90.0, rsi_exit = 50.0;
    // book_imbalance (needs the collector's bbo stream): bid share ≥ bi_min held for bi_hold_secs with
    // spread ≤ bi_max_spread_ticks → long (mirror ≤ 1−bi_min → short); flat when it normalises to bi_exit
    double bi_min = 0.70, bi_exit = 0.55, bi_max_spread_ticks = 2.0; int bi_hold_secs = 5;
    // ema_ribbon: three stacked EMAs confirm the trend (stricter than ema_pullback's
    // 2-line cross); entry is a pullback to the MID line, reusing pullback_tol_atr /
    // pullback_lookback. Flips flat (exit_on_flip) the moment the stack unstacks.
    int ribbon_fast = 8, ribbon_mid = 21, ribbon_slow = 50;
    // thrust_fade: thrust_bars consecutive same-direction closes covering
    // ≥ thrust_min_atr×ATR mark a parabolic run; a bar that fails to make a new
    // extreme and closes back thrust_retrace_frac of the way through the last
    // thrust bar's range fades it; target thrust_target_atr×ATR from the fade entry.
    int thrust_bars = 4; double thrust_min_atr = 2.5, thrust_retrace_frac = 0.5, thrust_target_atr = 1.0;
    // ── tape (order-flow) modes: every tick carries the aggressor side, so each tf bar has
    // volume v and aggressor-buy volume bv (bar delta = 2·bv − v, buy share = bv / v).
    // absorption_reversal: a bar with volume ≥ abs_vol_mult × the avg of the prior vol_avg_bars
    // bars but range ≤ abs_max_range_atr×ATR, ending a ≥ abs_min_move_atr×ATR move over
    // abs_move_bars bars (heavy volume, no progress = the passive side absorbing) arms a fade;
    // within abs_arm_bars, a close back through the absorption bar's midpoint enters against the
    // move. abs_delta_min > 0 also requires the aggressors to sit on the absorbed side (buy
    // share ≥ x for an up-move).
    double abs_vol_mult = 2.0, abs_max_range_atr = 0.5, abs_min_move_atr = 1.5, abs_delta_min = 0.0;
    int abs_move_bars = 5, abs_arm_bars = 2;
    // delta_divergence: price makes a new dd_bars-bar high while the rolling dd_bars-bar delta
    // sum does not (below its own max over the prior dd_bars windows) and the breakout bar's
    // delta ≤ 0 → sellers into a new high, fade it short (mirror long).
    int dd_bars = 20;
    // volume_burst: bar volume ≥ vb_vol_mult × avg, close in the top vb_close_loc of its range
    // with buy share ≥ vb_delta_min → continuation long (mirror short); vb_trend_agree also
    // requires ema_fast > ema_slow (mirror).
    double vb_vol_mult = 2.5, vb_close_loc = 0.7, vb_delta_min = 0.6; bool vb_trend_agree = true;
    // book_imbalance: bi_invert FADES the stacked side instead of following it — the paper fleet's
    // __inv overlay (imbalance_max) was the only book overlay with an edge (PF 2.19 vs 0.92 base,
    // 2026-09-25); this makes it a first-class trigger with its own hold/threshold variants.
    bool bi_invert = false;
    // ── families added 2026-10-01 (fleet expansion) ──
    // level_fade: a bar whose high (low) trades through the `level` high (low) by at most
    // lf_max_poke_atr×ATR (0 = any depth) and closes back inside fades the failed break; one per side
    // per session. level = overnight is only read once the overnight range is complete (09:30-17:00 ET).
    double lf_max_poke_atr = 1.0;
    // vwap_reclaim: ≥ vr_min_bars consecutive tf closes on one side of the session VWAP (anchor =
    // `session`), then a close back across it enters in the reclaim direction; one per side per session.
    int vr_min_bars = 10;
    // range_break: the high/low of the rb_from..rb_to clock window (ET HHMM, may wrap midnight; built
    // from 1-minute bars and kept until the 18:00 ET rollover, so an Asia range survives the 09:30
    // session start). Once the window has closed, a tf close beyond high/low ± rb_buffer_atr×ATR inside
    // win_start..win_end enters; one per side per day.
    int rb_from = 2000, rb_to = 200; double rb_buffer_atr = 0.0;
    // Order-flow ORB (2026-10-14, research: 2023-26 NY 5m PF 1.27 / Asia 15m PF 1.24 vs 1.16 / 1.05 unfiltered):
    // rb_of_filter +1 = take a break only when the window's net aggressor volume Σ(2·bv − v) / Σv agrees with
    // its direction (−1 = only when it disagrees, for the control); no aggressor data in the window = no trade.
    // rb_first_only = the first break of the day decides — a filtered-out first break ends the day.
    // rb_stop_range = stop at the other side of the range (entry_stop_hint(); PAPER ONLY — the executor refuses it).
    // rb_last_entry = no new break entry at/after this ET HHMM (0 = until win_end, which is also the flatten).
    int rb_of_filter = 0, rb_last_entry = 0; bool rb_first_only = false, rb_stop_range = false;
    // rb_min_range_atr > 0: trade only when the range is at least x × the prior session ATR14 (set_day_atr; unknown = no
    // trade). 2026-10-14: wide NY 5m ranges (≥ the 2023-24 median, 0.21 × ATR14) PF 1.43 vs 1.02 for tight ones.
    double rb_min_range_atr = 0.0;
    // Gap-side ORB (2026-10-31, research/preregistered/2026-10-31_orb_all_features.md, edge_lab orbx15_gap PASS +6.84 pts/trade
    // 2010-24, complement −1.90, 2025-26 +12.3): rb_gap_min_atr > 0 = take a break only in the direction of the session-open gap
    // vs the prior RTH close when |gap| ≥ x × ATR14 (no prior day / ATR / gap = no trade); a break the other way is skipped and
    // does not use up the gap side. rb_stop_atr > 0 = stop distance x × ATR14 (take_stop_dist(); unknown ATR = no trade).
    double rb_gap_min_atr = 0.0, rb_stop_atr = 0.0;
    // ORB 15 as tested (2026-11-09, research/preregistered/2026-11-09_orb_daily_tests.md + 2026-11-08_test_all_round.md T1, orb_new.py:
    // gap side, midpoint stop, hold 15:55 — +0.20 / +0.22 R 2010-19 / 2020-26). rb_touch = enter on the first TICK 1 tick beyond the
    // completed range (the research's stop order; the 1-min-close path is skipped; rb_to is exclusive — 09:30-09:44 = rb_from 930, rb_to 945). rb_stop_mid = stop 1 tick past the range midpoint
    // as an absolute price (no target unless tp_r). rb_gap_first = the first break of the day decides: a first break against the gap
    // (or on a zero gap) ends the day, as in the research. wf_skip_news also applies to range_break (no trade on a release morning).
    bool rb_touch = false, rb_stop_mid = false, rb_gap_first = false;
    // Conviction sizing (2026-11-01, research/preregistered/2026-11-01_conviction_sizing.md; gap_or_retest + range_break): score 1-4 at the
    // entry = gap in the trade's direction + overnight move (18:00 open → 09:30 open) in it + the 09:49 one-minute close in the trade-side
    // quarter of the 09:30–09:49 range + |09:49 close − open| ≥ 0.35 × that range. conv_size: score ≤ 1 → no trade, 2-3 → 1× the base
    // size, 4 → conv_mult × (take_size_mult(); the executor / paper broker multiply their vol-targeted or config qty, qty_max caps).
    // Found: score-2 trades ≈ 0 R, scores 3-4 carry the edge; +22.8 vs +14.1 pts per traded day on the gap retest 2011-24.
    bool conv_size = false; int conv_mult = 2;
    // VIX-change sizing (2026-11-01, research/preregistered/2026-11-01_regime_filters_live_set.md: "VIX fell ≥ 3 % yesterday" is the one
    // pre-open regime that helps every base — gap retest +17.0 vs +9.0 pts/trade, 2025-26 +25.9 vs −2.1 against; VIX rose ≥ 3 % ≈ 0).
    // vix_size_fall < 0: prior VIX close fell at least that much → size × vix_size_mult; vix_size_rise > 0: rose at least that much → no
    // trade. Unknown VIX = base size (fail-open on sizing, closed on nothing). Multiplies with conv_size; qty_max caps.
    double vix_size_fall = 0.0, vix_size_rise = 0.0; int vix_size_mult = 2;
    // vwap_wave (2026-10-27, founder's VWAP-SD wave fade; research/programs/ema721_wave_search.cpp lead config 5m · 2 SD ·
    // London · 2R): a tf bar trades through the anchor-session VWAP ± ww_k × VWAP SD (session "globex" = 18:00 VWAP) and
    // closes back inside → armed (a close beyond the band waits for the next close-back; the excursion's extreme is kept).
    // SELL at the close of the tf bar where EMA ema_fast crosses below EMA ema_slow while the close is still above VWAP;
    // BUY mirrored at the lower band. Stop = the excursion extreme + 1 tick (min ww_min_stop pts) via stop_dist, target =
    // tp_r × that (both live-runnable). The armed state expires ww_expire_min after the last bar past the band and resets
    // with the session. ww_last_entry = the last tf CLOSE (ET HHMM, inclusive) that may enter (0 = until win_end).
    double ww_k = 2.0, ww_min_stop = 2.0; int ww_expire_min = 60, ww_last_entry = 0;
    // absorption_zone (2026-10-07, founder spec "Absorption Strategy Spec for Claude Code"): on 5m bars,
    // classify the day at +30 / +60 min after the RTH open (5 votes: open vs prior value, opening range,
    // VWAP slope, cumulative delta, pullbacks) into Trend / Balance / Neutral. Trend: pullback into the
    // VWAP/EMA-20 zone (exists when |vwap-ema20| <= az_zone_width x ATR) in the opening-range-break
    // direction; Balance: fade at VWAP +/-2 SD toward VWAP; Neutral: no trades. Signal = a bar touching
    // the zone with volume >= az_vol_mult x avg and net aggressor flow AGAINST the trade
    // (delta <= -az_delta_thresh x volume, i.e. absorbed) that still closes in/above the zone, then within
    // az_trigger_window bars a close beyond the zone with delta in the trade's favour. Stop = extreme of
    // the absorption bars -/+ az_stop_ticks; targets from the spec (trend: VWAP+1SD / session high;
    // balance: VWAP / opposite 1SD). 1 contract cannot scale out, so az_exit chooses: "t1" all out at
    // target 1, "t2" stop to entry at t1 then out at t2, "trail" stop to entry at t1 then out on a 5m close
    // through EMA 20 (balance trades treat trail as t2). Stops / targets are checked on every tick; the
    // broker's own sl_points is only a catastrophe stop.
    std::string az_setups = "both";          // trend | balance | both
    bool   az_daytype = true;                // false: no classifier — trend setup by EMA bias, balance fade any day
    int    az_or_bars = 3;
    double az_zone_width = 0.5, az_tol = 0.25;          // x ATR
    int    az_absorb_bars = 2;
    double az_vol_mult = 1.2, az_delta_thresh = 0.15;
    bool   az_require_div = false; int az_div_ticks = 4, az_swing_bars = 12;
    int    az_trigger_window = 3, az_stop_ticks = 2;
    double az_min_rr = 1.0;
    std::string az_exit = "t1";              // t1 | t2 | trail
    int    az_from = 945, az_to = 1100;      // ENTRY window (ET HHMM); win_start..win_end is the holding window
    bool   az_ema200_bias = true; int az_ema_slow = 200;
    bool   az_require_slope = true; double az_slope_trend = 0.3, az_slope_balance = 0.15;
    bool   az_allow_reentry = true; double az_max_loss_R = -3.0;
    int    az_min_levels = 0;                // static levels stacked within tol of the zone (0 = not required)
    double az_surge_mult = 3.0;              // 60-min reclass: |cum delta| >= x x avg bar volume = "surging"
    // trend_confirm (2026-10-07, founder: "a dedicated uptrend/downtrend trend/momentum strategy with
    // confirmations of the regime, bid/ask line up, enough liquidity/volume, and it's trending").
    // Enters only when EVERY confirmation agrees: EMA stack fast>mid>slow with mid rising (mirror down),
    // Kaufman efficiency ratio >= tcf_er_min over tcf_er_bars, session-VWAP slope >= tcf_slope_min (x ATR
    // over 6 bars) and close on the trend side of VWAP, rolling aggressor buy share >= tcf_flow_min over
    // tcf_flow_bars (trigger bar delta with the trade), trigger volume >= tcf_vol_mult x avg, tf ATR in
    // points within [tcf_min_atr, tcf_max_atr] (0 = off). Any session: the VWAP anchor follows `session`
    // (rth / globex / window) and entries follow win_start..win_end, so London / Asia work as NY does. Entry:
    // "pullback" = a recent bar touched ema_fast while the trend held, then a close beyond the prior bar's
    // extreme; "breakout" = a close beyond the prior tcf_bo_bars extreme. Stop = pullback structure
    // -/+ 0.25 ATR capped at tcf_stop_atr x ATR; after +1R trail best -/+ tcf_trail_atr x ATR; optional
    // exit on a close through ema_mid and a fixed tcf_target_r target. Stops/targets are checked every
    // tick by the strategy; the broker's sl_points is a catastrophe stop only. Book alignment and
    // liquidity are NOT duplicated here: variants combine this mode with the existing host gates
    // (imbalance_min, liq_vol_min / liq_impact_max, regime_min_eff, regime_with_move, rvol_min).
    std::string tcf_entry = "pullback";      // pullback | breakout
    int    tcf_ema_fast = 9, tcf_ema_mid = 21, tcf_ema_slow = 50;
    int    tcf_er_bars = 10; double tcf_er_min = 0.35;
    double tcf_slope_min = 0.2; bool tcf_vwap_side = true;
    int    tcf_flow_bars = 5; double tcf_flow_min = 0.52;
    double tcf_vol_mult = 1.0;
    int    tcf_pb_bars = 5; double tcf_pb_tol_atr = 0.25;
    int    tcf_bo_bars = 20;
    double tcf_stop_atr = 1.5, tcf_trail_atr = 2.5; bool tcf_exit_ema = true; double tcf_target_r = 0.0;
    double tcf_min_atr = 0.0, tcf_max_atr = 0.0;   // volatility confirmation: tf ATR in POINTS within [min, max] (0 = off)
    // generic gates / exits usable by ANY mode
    int htf_tf_min = 0; int htf_ema = 21;        // >0: longs only when the htf close is above its EMA (mirror for shorts)
    double chandelier_mult = 0.0;                // >0: flatten when close falls chandelier_mult×ATR from the best price since entry

    static TrendConfig from_json_string(const std::string& t) {
        TrendConfig c;
        c.mode = jstr(t, "mode", c.mode);
        c.tf_min = jint(t, "tf_min", c.tf_min);
        c.win_start = jint(t, "win_start", c.win_start); c.win_end = jint(t, "win_end", c.win_end);
        c.session = jstr(t, "session", c.session);
        c.allow_longs = jbool(t, "allow_longs", c.allow_longs); c.allow_shorts = jbool(t, "allow_shorts", c.allow_shorts);
        c.exit_on_flip = jbool(t, "exit_on_flip", c.exit_on_flip);
        c.time_stop_min = jint(t, "time_stop_min", c.time_stop_min);
        c.atr_len = jint(t, "atr_len", c.atr_len);
        c.donchian_n = jint(t, "donchian_n", c.donchian_n);
        c.ema_fast = jint(t, "ema_fast", c.ema_fast); c.ema_slow = jint(t, "ema_slow", c.ema_slow);
        c.pullback_tol_atr = jdbl(t, "pullback_tol_atr", c.pullback_tol_atr);
        c.pullback_lookback = jint(t, "pullback_lookback", c.pullback_lookback);
        c.vwap_slope_bars = jint(t, "vwap_slope_bars", c.vwap_slope_bars); c.vwap_tol_atr = jdbl(t, "vwap_tol_atr", c.vwap_tol_atr);
        c.vl_cells = jstr(t, "vl_cells", c.vl_cells); c.vl_slope_sd = jdbl(t, "vl_slope_sd", c.vl_slope_sd); c.vl_path_min = jdbl(t, "vl_path_min", c.vl_path_min);
        c.vl_gap_min_atr = jdbl(t, "vl_gap_min_atr", c.vl_gap_min_atr); c.vl_stop_sd = jdbl(t, "vl_stop_sd", c.vl_stop_sd); c.vl_stop_min = jdbl(t, "vl_stop_min", c.vl_stop_min);
        c.vl_ec_stop_atr = jdbl(t, "vl_ec_stop_atr", c.vl_ec_stop_atr); c.vl_leave_sd = jdbl(t, "vl_leave_sd", c.vl_leave_sd); c.vl_tick = jdbl(t, "vl_tick", c.vl_tick);
        c.vl_ema_fast = jint(t, "vl_ema_fast", c.vl_ema_fast); c.vl_ema_slow = jint(t, "vl_ema_slow", c.vl_ema_slow);
        c.drive_minutes = jint(t, "drive_minutes", c.drive_minutes); c.drive_min_atr = jdbl(t, "drive_min_atr", c.drive_min_atr);
        c.drive_entry_from = jint(t, "drive_entry_from", c.drive_entry_from); c.drive_entry_to = jint(t, "drive_entry_to", c.drive_entry_to);
        c.drive_day_atr = jbool(t, "drive_day_atr", c.drive_day_atr); c.drive_market = jbool(t, "drive_market", c.drive_market);
        c.drive_score_min = jint(t, "drive_score_min", c.drive_score_min); c.drive_score_big = jdbl(t, "drive_score_big", c.drive_score_big);
        c.drive_score_units = jbool(t, "drive_score_units", c.drive_score_units); c.drive_stop_atr = jdbl(t, "drive_stop_atr", c.drive_stop_atr);
        c.drive_late_count = jint(t, "drive_late_count", c.drive_late_count); c.drive_late_minutes = jint(t, "drive_late_minutes", c.drive_late_minutes);
        c.drive_late_step = jint(t, "drive_late_step", c.drive_late_step); c.drive_late_min_atr = jdbl(t, "drive_late_min_atr", c.drive_late_min_atr);
        c.drive_late_only = jbool(t, "drive_late_only", c.drive_late_only);
        c.drive_late_last_min_atr = jdbl(t, "drive_late_last_min_atr", c.drive_late_last_min_atr);
        c.gr_gap_min_atr = jdbl(t, "gr_gap_min_atr", c.gr_gap_min_atr); c.gr_min_eff = jdbl(t, "gr_min_eff", c.gr_min_eff);
        c.gr_path_n = jint(t, "gr_path_n", c.gr_path_n); c.gr_path_min = jdbl(t, "gr_path_min", c.gr_path_min); c.gr_trail_r = jdbl(t, "gr_trail_r", c.gr_trail_r);
        c.gr_last_entry = jint(t, "gr_last_entry", c.gr_last_entry); c.gr_skip_rollwin = jbool(t, "gr_skip_rollwin", c.gr_skip_rollwin); c.ts_model = jstr(t, "ts_model", c.ts_model);
        c.sc_at = jint(t, "sc_at", c.sc_at); c.sc_min_atr = jdbl(t, "sc_min_atr", c.sc_min_atr); c.sc_stop_atr = jdbl(t, "sc_stop_atr", c.sc_stop_atr);
        c.drive_flow_agree = jbool(t, "drive_flow_agree", c.drive_flow_agree); c.gr_flow_agree = jbool(t, "gr_flow_agree", c.gr_flow_agree);
        c.bg_gap_min_atr = jdbl(t, "bg_gap_min_atr", c.bg_gap_min_atr); c.bg_box_ratio = jdbl(t, "bg_box_ratio", c.bg_box_ratio);
        c.mom_window = jint(t, "mom_window", c.mom_window); c.mom_ema_len = jint(t, "mom_ema_len", c.mom_ema_len);
        c.mom_eff = jdbl(t, "mom_eff", c.mom_eff); c.mom_ema_tol_atr = jdbl(t, "mom_ema_tol_atr", c.mom_ema_tol_atr);
        c.mom_stop_atr = jdbl(t, "mom_stop_atr", c.mom_stop_atr);
        c.mom_entry_ema = jbool(t, "mom_entry_ema", c.mom_entry_ema); c.mom_stop_after_loss = jbool(t, "mom_stop_after_loss", c.mom_stop_after_loss);
        c.mom_entry = jstr(t, "mom_entry", c.mom_entry); c.mom_vwap_tol_atr = jdbl(t, "mom_vwap_tol_atr", c.mom_vwap_tol_atr); c.mom_dip_atr = jdbl(t, "mom_dip_atr", c.mom_dip_atr); c.mom_last_entry = jint(t, "mom_last_entry", c.mom_last_entry); c.mom_need_plan = jbool(t, "mom_need_plan", c.mom_need_plan);
        c.pd_source = jstr(t, "pd_source", c.pd_source); c.pd_at = jint(t, "pd_at", c.pd_at); c.pd_unit_qty = jint(t, "pd_unit_qty", c.pd_unit_qty); c.pd_vband_sd = jdbl(t, "pd_vband_sd", c.pd_vband_sd); c.pd_skip_rollwin = jbool(t, "pd_skip_rollwin", c.pd_skip_rollwin); c.pd_presence_qty = jint(t, "pd_presence_qty", c.pd_presence_qty); c.pd_presence_pts = jdbl(t, "pd_presence_pts", c.pd_presence_pts); c.pd_mom_window = jint(t, "pd_mom_window", c.pd_mom_window);
        c.gb_gap_min_atr = jdbl(t, "gb_gap_min_atr", c.gb_gap_min_atr); c.gb_stop_atr = jdbl(t, "gb_stop_atr", c.gb_stop_atr);
        c.gb_from = jint(t, "gb_from", c.gb_from); c.gb_to = jint(t, "gb_to", c.gb_to);
        c.bdh_gap_min_atr = jdbl(t, "bdh_gap_min_atr", c.bdh_gap_min_atr); c.bdh_from = jint(t, "bdh_from", c.bdh_from);
        c.bdh_to = jint(t, "bdh_to", c.bdh_to); c.bdh_far_stop = jbool(t, "bdh_far_stop", c.bdh_far_stop);
        c.mpb_n = jint(t, "mpb_n", c.mpb_n); c.mpb_er = jdbl(t, "mpb_er", c.mpb_er); c.mpb_stop_atr = jdbl(t, "mpb_stop_atr", c.mpb_stop_atr);
        c.mpb_near_atr = jdbl(t, "mpb_near_atr", c.mpb_near_atr); c.mpb_from = jint(t, "mpb_from", c.mpb_from); c.mpb_to = jint(t, "mpb_to", c.mpb_to);
        c.f5_m = jdbl(t, "f5_m", c.f5_m); c.f5_flag_ratio = jdbl(t, "f5_flag_ratio", c.f5_flag_ratio); c.f5_min_eff = jdbl(t, "f5_min_eff", c.f5_min_eff); c.f5_from = jint(t, "f5_from", c.f5_from); c.f5_to = jint(t, "f5_to", c.f5_to);
        c.pd_min_eff = jdbl(t, "pd_min_eff", c.pd_min_eff); c.pd_gap_min_atr = jdbl(t, "pd_gap_min_atr", c.pd_gap_min_atr);
        c.pd_mom_eff = jdbl(t, "pd_mom_eff", c.pd_mom_eff); c.pd_stop_atr = jdbl(t, "pd_stop_atr", c.pd_stop_atr);
        c.ft_tf = jint(t, "ft_tf", c.ft_tf); c.ft_take = jbool(t, "ft_take", c.ft_take);
        c.ft_min_pole_atr = jdbl(t, "ft_min_pole_atr", c.ft_min_pole_atr); c.ft_flow_max = jdbl(t, "ft_flow_max", c.ft_flow_max);
        c.ft_vwap_slope_sd = jdbl(t, "ft_vwap_slope_sd", c.ft_vwap_slope_sd);
        c.wf_tfs = jstr(t, "wf_tfs", c.wf_tfs); c.wf_from = jint(t, "wf_from", c.wf_from); c.wf_to = jint(t, "wf_to", c.wf_to);
        c.wf_green_stop = jbool(t, "wf_green_stop", c.wf_green_stop); c.wf_risk_usd = jdbl(t, "wf_risk_usd", c.wf_risk_usd);
        c.wf_first_pb = jbool(t, "wf_first_pb", c.wf_first_pb);
        c.wf_gap = jbool(t, "wf_gap", c.wf_gap); c.wf_gap_max_file = jstr(t, "wf_gap_max_file", c.wf_gap_max_file);
        c.wf_ahead_file = jstr(t, "wf_ahead_file", c.wf_ahead_file);
        c.wf_straight_file = jstr(t, "wf_straight_file", c.wf_straight_file); c.wf_straight_bars = jint(t, "wf_straight_bars", c.wf_straight_bars);
        c.wf_tgt_k = jdbl(t, "wf_tgt_k", c.wf_tgt_k);
        c.wf_sess_start = jint(t, "wf_sess_start", c.wf_sess_start); c.wf_sess_len = jint(t, "wf_sess_len", c.wf_sess_len);
        c.wf_trail_r = jdbl(t, "wf_trail_r", c.wf_trail_r);
        c.wf_skip_news = jstr(t, "wf_skip_news", c.wf_skip_news);
        c.wf_max_stop_pts = jdbl(t, "wf_max_stop_pts", c.wf_max_stop_pts); c.wf_pass_usd = jdbl(t, "wf_pass_usd", c.wf_pass_usd);
        c.wf_pass_pad_pts = jdbl(t, "wf_pass_pad_pts", c.wf_pass_pad_pts);
        c.wf_entry = jstr(t, "wf_entry", c.wf_entry);
        c.wf_trig_ticks = jint(t, "wf_trig_ticks", c.wf_trig_ticks); c.wf_confirm = jbool(t, "wf_confirm", c.wf_confirm);
        // shape grid (2026-11-07, research/preregistered/2026-11-07_flag_shape_grid.md): every default = the value wf_scan /
        // wf_on_m1 hard-coded before, so a config without these keys replays byte-identical.
        c.wf_pole_x = jdbl(t, "wf_pole_x", c.wf_pole_x); c.wf_pole_up = jdbl(t, "wf_pole_up", c.wf_pole_up);
        c.wf_pull_lo = jdbl(t, "wf_pull_lo", c.wf_pull_lo); c.wf_pull_hi = jdbl(t, "wf_pull_hi", c.wf_pull_hi);
        c.wf_flag_range = jdbl(t, "wf_flag_range", c.wf_flag_range); c.wf_wick = jdbl(t, "wf_wick", c.wf_wick);
        c.wf_pos = jdbl(t, "wf_pos", c.wf_pos); c.wf_straight = jdbl(t, "wf_straight", c.wf_straight);
        c.wf_pole_bars = jint(t, "wf_pole_bars", c.wf_pole_bars); c.wf_flag_bars = jint(t, "wf_flag_bars", c.wf_flag_bars);
        c.lf_delta_min = jdbl(t, "lf_delta_min", c.lf_delta_min); c.lf_stop_atr = jdbl(t, "lf_stop_atr", c.lf_stop_atr);
        c.round_step = jdbl(t, "round_step", c.round_step);
        c.drive_gap_agree = jdbl(t, "drive_gap_agree", c.drive_gap_agree);
        c.drive_prev_extreme = jdbl(t, "drive_prev_extreme", c.drive_prev_extreme);
        c.drive_exit_vwap = jbool(t, "drive_exit_vwap", c.drive_exit_vwap);
        c.drive_exit_stall_min = jint(t, "drive_exit_stall_min", c.drive_exit_stall_min);
        c.drive_exit_stall_r = jdbl(t, "drive_exit_stall_r", c.drive_exit_stall_r);
        c.gap_min_pts = jdbl(t, "gap_min_pts", c.gap_min_pts); c.gap_wait_min = jint(t, "gap_wait_min", c.gap_wait_min);
        c.gap_fill_frac = jdbl(t, "gap_fill_frac", c.gap_fill_frac);
        c.ab_k = jdbl(t, "ab_k", c.ab_k); c.ab_anchor = jstr(t, "ab_anchor", c.ab_anchor); c.ab_day_atr = jbool(t, "ab_day_atr", c.ab_day_atr);
        c.os_trend_atr = jdbl(t, "os_trend_atr", c.os_trend_atr); c.os_eff = jdbl(t, "os_eff", c.os_eff); c.os_vwap_sd = jdbl(t, "os_vwap_sd", c.os_vwap_sd);
        c.os_rvol = jdbl(t, "os_rvol", c.os_rvol); c.os_stop_atr = jdbl(t, "os_stop_atr", c.os_stop_atr);
        c.vp_style = jstr(t, "vp_style", c.vp_style); c.vp_va_frac = jdbl(t, "vp_va_frac", c.vp_va_frac); c.vp_tol_atr = jdbl(t, "vp_tol_atr", c.vp_tol_atr);
        c.hold_entry_hhmm = jint(t, "hold_entry_hhmm", c.hold_entry_hhmm); c.hold_dir = jint(t, "hold_dir", c.hold_dir);
        c.hold_tom = jbool(t, "hold_tom", c.hold_tom); c.hold_pre_event = jbool(t, "hold_pre_event", c.hold_pre_event); c.hold_up_day = jbool(t, "hold_up_day", c.hold_up_day);
        c.hold_pre_event_fomc_only = jbool(t, "hold_pre_event_fomc_only", c.hold_pre_event_fomc_only);
        c.hold_dow = jint(t, "hold_dow", c.hold_dow);
        c.hold_prev_body_max = jdbl(t, "hold_prev_body_max", c.hold_prev_body_max); c.hold_prev_range_min = jdbl(t, "hold_prev_range_min", c.hold_prev_range_min);
        c.hold_prev_down = jbool(t, "hold_prev_down", c.hold_prev_down); c.hold_dip_atr = jdbl(t, "hold_dip_atr", c.hold_dip_atr);
        c.hold_dip_until = jint(t, "hold_dip_until", c.hold_dip_until);
        c.hold_combo3 = jbool(t, "hold_combo3", c.hold_combo3);
        c.combo_ibs = jdbl(t, "combo_ibs", c.combo_ibs); c.combo_vix_min = jdbl(t, "combo_vix_min", c.combo_vix_min);
        c.combo_stack = jbool(t, "combo_stack", c.combo_stack);
        c.hold_prev_ibs_max = jdbl(t, "hold_prev_ibs_max", c.hold_prev_ibs_max); c.hold_rsi2_max = jdbl(t, "hold_rsi2_max", c.hold_rsi2_max);
        c.hold_exit_ibs_min = jdbl(t, "hold_exit_ibs_min", c.hold_exit_ibs_min); c.hold_down_streak = jint(t, "hold_down_streak", c.hold_down_streak);
        c.hold_donchian = jint(t, "hold_donchian", c.hold_donchian); c.hold_above_sma = jint(t, "hold_above_sma", c.hold_above_sma);
        c.hold_days = jint(t, "hold_days", c.hold_days); c.hold_exit_up_close = jbool(t, "hold_exit_up_close", c.hold_exit_up_close);
        c.hold_weak_any = jbool(t, "hold_weak_any", c.hold_weak_any); c.hold_vix_any = jbool(t, "hold_vix_any", c.hold_vix_any);
        c.hold_trend_fade = jbool(t, "hold_trend_fade", c.hold_trend_fade); c.htd_range_min = jdbl(t, "htd_range_min", c.htd_range_min);
        c.htd_body_min = jdbl(t, "htd_body_min", c.htd_body_min); c.htd_close_frac = jdbl(t, "htd_close_frac", c.htd_close_frac);
        c.nm_days = jint(t, "nm_days", c.nm_days); c.nm_check_min = jint(t, "nm_check_min", c.nm_check_min);
        c.hold_vix_min = jdbl(t, "hold_vix_min", c.hold_vix_min); c.hold_vix_rise_min = jdbl(t, "hold_vix_rise_min", c.hold_vix_rise_min);
        c.hold_vix_pct_min = jdbl(t, "hold_vix_pct_min", c.hold_vix_pct_min);
        c.vix_min = jdbl(t, "vix_min", c.vix_min); c.vix_rise_min = jdbl(t, "vix_rise_min", c.vix_rise_min);
        c.vix_chg1_max = jdbl(t, "vix_chg1_max", c.vix_chg1_max);
        c.skip_fomc_day = jbool(t, "skip_fomc_day", c.skip_fomc_day);
        c.vix_pct_min = jdbl(t, "vix_pct_min", c.vix_pct_min); c.vix_any = jbool(t, "vix_any", c.vix_any);
        c.stack_wc_units = jint(t, "stack_wc_units", c.stack_wc_units); c.stack_vix_units = jint(t, "stack_vix_units", c.stack_vix_units);
        c.stack_both_units = jint(t, "stack_both_units", c.stack_both_units); c.stack_wc_ibs = jdbl(t, "stack_wc_ibs", c.stack_wc_ibs);
        c.stack_vix_min = jdbl(t, "stack_vix_min", c.stack_vix_min); c.stack_vix_rise_min = jdbl(t, "stack_vix_rise_min", c.stack_vix_rise_min);
        c.stack_vix_pct_min = jdbl(t, "stack_vix_pct_min", c.stack_vix_pct_min);
        c.ort_minutes = jint(t, "ort_minutes", c.ort_minutes); c.ort_tol_atr = jdbl(t, "ort_tol_atr", c.ort_tol_atr); c.ort_max_bars = jint(t, "ort_max_bars", c.ort_max_bars);
        c.gf_min_pts = jdbl(t, "gf_min_pts", c.gf_min_pts); c.gf_wait_min = jint(t, "gf_wait_min", c.gf_wait_min); c.gf_fill_frac = jdbl(t, "gf_fill_frac", c.gf_fill_frac);
        c.nb_hhmm = jint(t, "nb_hhmm", c.nb_hhmm); c.nb_range_min = jint(t, "nb_range_min", c.nb_range_min); c.nb_window_min = jint(t, "nb_window_min", c.nb_window_min);
        c.nb_event_only = jbool(t, "nb_event_only", c.nb_event_only);
        c.ib_minutes = jint(t, "ib_minutes", c.ib_minutes); c.ib_ext = jdbl(t, "ib_ext", c.ib_ext); c.ib_min_atr = jdbl(t, "ib_min_atr", c.ib_min_atr);
        c.level = jstr(t, "level", c.level); c.vol_mult = jdbl(t, "vol_mult", c.vol_mult); c.vol_avg_bars = jint(t, "vol_avg_bars", c.vol_avg_bars);
        c.bb_len = jint(t, "bb_len", c.bb_len); c.bb_mult = jdbl(t, "bb_mult", c.bb_mult); c.kc_mult = jdbl(t, "kc_mult", c.kc_mult);
        c.squeeze_bars = jint(t, "squeeze_bars", c.squeeze_bars);
        c.st_len = jint(t, "st_len", c.st_len); c.st_mult = jdbl(t, "st_mult", c.st_mult);
        c.nr_n = jint(t, "nr_n", c.nr_n);
        c.rs_lookback_min = jint(t, "rs_lookback_min", c.rs_lookback_min); c.rs_min_bp = jdbl(t, "rs_min_bp", c.rs_min_bp);
        c.tod_hhmm = jint(t, "tod_hhmm", c.tod_hhmm); c.tod_lookback_min = jint(t, "tod_lookback_min", c.tod_lookback_min);
        c.tod_min_atr = jdbl(t, "tod_min_atr", c.tod_min_atr); c.tod_window_min = jint(t, "tod_window_min", c.tod_window_min);
        c.tod_min_er = jdbl(t, "tod_min_er", c.tod_min_er); c.tod_vwap_agree = jbool(t, "tod_vwap_agree", c.tod_vwap_agree);
        c.tod_open_agree = jbool(t, "tod_open_agree", c.tod_open_agree); c.tod_stop_atr = jdbl(t, "tod_stop_atr", c.tod_stop_atr);
        c.td_check_min = jint(t, "td_check_min", c.td_check_min); c.td_min_atr = jdbl(t, "td_min_atr", c.td_min_atr);
        c.td_vwap_frac = jdbl(t, "td_vwap_frac", c.td_vwap_frac); c.td_pullback = jstr(t, "td_pullback", c.td_pullback);
        c.fb_bars = jint(t, "fb_bars", c.fb_bars);
        c.ichi_tenkan = jint(t, "ichi_tenkan", c.ichi_tenkan); c.ichi_kijun = jint(t, "ichi_kijun", c.ichi_kijun); c.ichi_senkou = jint(t, "ichi_senkou", c.ichi_senkou);
        c.roc_bars = jint(t, "roc_bars", c.roc_bars); c.roc_min_atr = jdbl(t, "roc_min_atr", c.roc_min_atr); c.roc_hi_bars = jint(t, "roc_hi_bars", c.roc_hi_bars);
        c.dt_bars = jint(t, "dt_bars", c.dt_bars);
        c.fib_swing_bars = jint(t, "fib_swing_bars", c.fib_swing_bars); c.fib_lo = jdbl(t, "fib_lo", c.fib_lo); c.fib_hi = jdbl(t, "fib_hi", c.fib_hi);
        c.mr_dev_atr = jdbl(t, "mr_dev_atr", c.mr_dev_atr); c.mr_target_atr = jdbl(t, "mr_target_atr", c.mr_target_atr);
        c.rsi_len = jint(t, "rsi_len", c.rsi_len); c.rsi_buy = jdbl(t, "rsi_buy", c.rsi_buy); c.rsi_sell = jdbl(t, "rsi_sell", c.rsi_sell); c.rsi_exit = jdbl(t, "rsi_exit", c.rsi_exit);
        c.htf_tf_min = jint(t, "htf_tf_min", c.htf_tf_min); c.htf_ema = jint(t, "htf_ema", c.htf_ema);
        c.bi_min = jdbl(t, "bi_min", c.bi_min); c.bi_exit = jdbl(t, "bi_exit", c.bi_exit);
        c.bi_max_spread_ticks = jdbl(t, "bi_max_spread_ticks", c.bi_max_spread_ticks); c.bi_hold_secs = jint(t, "bi_hold_secs", c.bi_hold_secs);
        c.chandelier_mult = jdbl(t, "chandelier_mult", c.chandelier_mult);
        c.ribbon_fast = jint(t, "ribbon_fast", c.ribbon_fast); c.ribbon_mid = jint(t, "ribbon_mid", c.ribbon_mid);
        c.ribbon_slow = jint(t, "ribbon_slow", c.ribbon_slow);
        c.thrust_bars = jint(t, "thrust_bars", c.thrust_bars); c.thrust_min_atr = jdbl(t, "thrust_min_atr", c.thrust_min_atr);
        c.thrust_retrace_frac = jdbl(t, "thrust_retrace_frac", c.thrust_retrace_frac);
        c.thrust_target_atr = jdbl(t, "thrust_target_atr", c.thrust_target_atr);
        c.abs_vol_mult = jdbl(t, "abs_vol_mult", c.abs_vol_mult); c.abs_max_range_atr = jdbl(t, "abs_max_range_atr", c.abs_max_range_atr);
        c.abs_min_move_atr = jdbl(t, "abs_min_move_atr", c.abs_min_move_atr); c.abs_delta_min = jdbl(t, "abs_delta_min", c.abs_delta_min);
        c.abs_move_bars = jint(t, "abs_move_bars", c.abs_move_bars); c.abs_arm_bars = jint(t, "abs_arm_bars", c.abs_arm_bars);
        c.dd_bars = jint(t, "dd_bars", c.dd_bars);
        c.vb_vol_mult = jdbl(t, "vb_vol_mult", c.vb_vol_mult); c.vb_close_loc = jdbl(t, "vb_close_loc", c.vb_close_loc);
        c.vb_delta_min = jdbl(t, "vb_delta_min", c.vb_delta_min); c.vb_trend_agree = jbool(t, "vb_trend_agree", c.vb_trend_agree);
        c.bi_invert = jbool(t, "bi_invert", c.bi_invert);
        c.lf_max_poke_atr = jdbl(t, "lf_max_poke_atr", c.lf_max_poke_atr);
        c.vr_min_bars = jint(t, "vr_min_bars", c.vr_min_bars);
        c.rb_from = jint(t, "rb_from", c.rb_from); c.rb_to = jint(t, "rb_to", c.rb_to); c.rb_buffer_atr = jdbl(t, "rb_buffer_atr", c.rb_buffer_atr);
        c.rb_of_filter = jint(t, "rb_of_filter", c.rb_of_filter); c.rb_first_only = jbool(t, "rb_first_only", c.rb_first_only);
        c.rb_stop_range = jbool(t, "rb_stop_range", c.rb_stop_range); c.rb_last_entry = jint(t, "rb_last_entry", c.rb_last_entry);
        c.rb_min_range_atr = jdbl(t, "rb_min_range_atr", c.rb_min_range_atr);
        c.rb_gap_min_atr = jdbl(t, "rb_gap_min_atr", c.rb_gap_min_atr); c.rb_stop_atr = jdbl(t, "rb_stop_atr", c.rb_stop_atr);
        c.rb_touch = jbool(t, "rb_touch", c.rb_touch); c.rb_stop_mid = jbool(t, "rb_stop_mid", c.rb_stop_mid); c.rb_gap_first = jbool(t, "rb_gap_first", c.rb_gap_first);
        c.conv_size = jbool(t, "conv_size", c.conv_size); c.conv_mult = jint(t, "conv_mult", c.conv_mult);
        c.vix_size_fall = jdbl(t, "vix_size_fall", c.vix_size_fall); c.vix_size_rise = jdbl(t, "vix_size_rise", c.vix_size_rise); c.vix_size_mult = jint(t, "vix_size_mult", c.vix_size_mult);
        c.ww_k = jdbl(t, "ww_k", c.ww_k); c.ww_min_stop = jdbl(t, "ww_min_stop", c.ww_min_stop);
        c.ww_expire_min = jint(t, "ww_expire_min", c.ww_expire_min); c.ww_last_entry = jint(t, "ww_last_entry", c.ww_last_entry);
        c.az_setups = jstr(t, "az_setups", c.az_setups); c.az_daytype = jbool(t, "az_daytype", c.az_daytype);
        c.az_or_bars = jint(t, "az_or_bars", c.az_or_bars);
        c.az_zone_width = jdbl(t, "az_zone_width", c.az_zone_width); c.az_tol = jdbl(t, "az_tol", c.az_tol);
        c.az_absorb_bars = jint(t, "az_absorb_bars", c.az_absorb_bars);
        c.az_vol_mult = jdbl(t, "az_vol_mult", c.az_vol_mult); c.az_delta_thresh = jdbl(t, "az_delta_thresh", c.az_delta_thresh);
        c.az_require_div = jbool(t, "az_require_div", c.az_require_div);
        c.az_div_ticks = jint(t, "az_div_ticks", c.az_div_ticks); c.az_swing_bars = jint(t, "az_swing_bars", c.az_swing_bars);
        c.az_trigger_window = jint(t, "az_trigger_window", c.az_trigger_window); c.az_stop_ticks = jint(t, "az_stop_ticks", c.az_stop_ticks);
        c.az_min_rr = jdbl(t, "az_min_rr", c.az_min_rr); c.az_exit = jstr(t, "az_exit", c.az_exit);
        c.az_from = jint(t, "az_from", c.az_from); c.az_to = jint(t, "az_to", c.az_to);
        c.az_ema200_bias = jbool(t, "az_ema200_bias", c.az_ema200_bias); c.az_ema_slow = jint(t, "az_ema_slow", c.az_ema_slow);
        c.az_require_slope = jbool(t, "az_require_slope", c.az_require_slope);
        c.az_slope_trend = jdbl(t, "az_slope_trend", c.az_slope_trend); c.az_slope_balance = jdbl(t, "az_slope_balance", c.az_slope_balance);
        c.az_allow_reentry = jbool(t, "az_allow_reentry", c.az_allow_reentry); c.az_max_loss_R = jdbl(t, "az_max_loss_R", c.az_max_loss_R);
        c.az_min_levels = jint(t, "az_min_levels", c.az_min_levels); c.az_surge_mult = jdbl(t, "az_surge_mult", c.az_surge_mult);
        c.tcf_entry = jstr(t, "tcf_entry", c.tcf_entry);
        c.tcf_ema_fast = jint(t, "tcf_ema_fast", c.tcf_ema_fast); c.tcf_ema_mid = jint(t, "tcf_ema_mid", c.tcf_ema_mid);
        c.tcf_ema_slow = jint(t, "tcf_ema_slow", c.tcf_ema_slow);
        c.tcf_er_bars = jint(t, "tcf_er_bars", c.tcf_er_bars); c.tcf_er_min = jdbl(t, "tcf_er_min", c.tcf_er_min);
        c.tcf_slope_min = jdbl(t, "tcf_slope_min", c.tcf_slope_min); c.tcf_vwap_side = jbool(t, "tcf_vwap_side", c.tcf_vwap_side);
        c.tcf_flow_bars = jint(t, "tcf_flow_bars", c.tcf_flow_bars); c.tcf_flow_min = jdbl(t, "tcf_flow_min", c.tcf_flow_min);
        c.tcf_vol_mult = jdbl(t, "tcf_vol_mult", c.tcf_vol_mult);
        c.tcf_pb_bars = jint(t, "tcf_pb_bars", c.tcf_pb_bars); c.tcf_pb_tol_atr = jdbl(t, "tcf_pb_tol_atr", c.tcf_pb_tol_atr);
        c.tcf_bo_bars = jint(t, "tcf_bo_bars", c.tcf_bo_bars);
        c.tcf_stop_atr = jdbl(t, "tcf_stop_atr", c.tcf_stop_atr); c.tcf_trail_atr = jdbl(t, "tcf_trail_atr", c.tcf_trail_atr);
        c.tcf_exit_ema = jbool(t, "tcf_exit_ema", c.tcf_exit_ema); c.tcf_target_r = jdbl(t, "tcf_target_r", c.tcf_target_r);
        c.tcf_min_atr = jdbl(t, "tcf_min_atr", c.tcf_min_atr); c.tcf_max_atr = jdbl(t, "tcf_max_atr", c.tcf_max_atr);
        {   // multi: "modes" is a comma list; per-mode keys are read for every listed mode
            const std::string list = jstr(t, "modes", ""); size_t a = 0;
            while (a < list.size()) { size_t e = list.find(',', a); if (e == std::string::npos) e = list.size();
                std::string m = list.substr(a, e - a); m.erase(0, m.find_first_not_of(' ')); m.erase(m.find_last_not_of(' ') + 1);
                if (!m.empty()) c.multi_modes.push_back(m); a = e + 1; }
            c.multi_phase = jstr(t, "multi_phase", c.multi_phase); c.multi_atr_ref = jdbl(t, "multi_atr_ref", c.multi_atr_ref);
            for (const auto& m : c.multi_modes) {
                c.multi_qty_eval[m] = jint(t, "multi_qty_eval_" + m, 0); c.multi_qty_funded[m] = jint(t, "multi_qty_funded_" + m, 0);
                c.multi_tp_r[m] = jdbl(t, "multi_tp_r_" + m, -1.0); c.multi_stop[m] = jdbl(t, "multi_stop_" + m, 0.0);
            }
        }
        return c;
    }

private:
    // Minimal flat-JSON readers (same shape as the other configs; no nesting).
    static std::string raw(const std::string& s, const std::string& key) {
        std::string k = "\"" + key + "\"";
        size_t p = s.find(k); if (p == std::string::npos) return "";
        p = s.find(':', p + k.size()); if (p == std::string::npos) return "";
        ++p; while (p < s.size() && std::isspace((unsigned char)s[p])) ++p;
        size_t e = p;
        if (p < s.size() && s[p] == '"') { e = s.find('"', p + 1); return e == std::string::npos ? "" : s.substr(p + 1, e - p - 1); }
        while (e < s.size() && s[e] != ',' && s[e] != '}' && !std::isspace((unsigned char)s[e])) ++e;
        return s.substr(p, e - p);
    }
    static int jint(const std::string& s, const std::string& k, int d) { auto v = raw(s, k); return v.empty() ? d : std::atoi(v.c_str()); }
    static double jdbl(const std::string& s, const std::string& k, double d) { auto v = raw(s, k); return v.empty() ? d : std::atof(v.c_str()); }
    static bool jbool(const std::string& s, const std::string& k, bool d) { auto v = raw(s, k); return v.empty() ? d : (v == "true" || v == "1"); }
    static std::string jstr(const std::string& s, const std::string& k, const std::string& d) { auto v = raw(s, k); return v.empty() ? d : v; }
};

struct TrendSession {
    int    trades_today = 0;
    bool   in_position  = false;
    bool   risk_halted  = false;
    std::string halt_reason;
    // exposed for the position row / logs (no opening range here)
    double orb_high = 0.0, orb_low = 0.0; bool orb_set = false;
};

class TrendStrategy {
public:
    using SignalCallback = std::function<void(OrbSignal, double, const std::string&)>;
    struct Bar { int mod = -1; int64_t ts = 0; double o = 0, h = 0, l = 0, c = 0; double v = 0; double bv = 0; };   // bv = aggressor-buy volume

    TrendStrategy(const TrendConfig& tc, const OrbConfig& risk) : tc_(tc), risk_(risk) {
        if (tc_.tf_min < 1) tc_.tf_min = 1;
        if (tc_.mode == "vwap_level") vl_parse_cells();
        if (!tc_.wf_skip_news.empty()) wf_load_news();
        if (!tc_.ts_model.empty()) {
            if (ts_.load(tc_.ts_model)) LOG("[TREND %s] take/skip model %s: %zu trees, %zu features (%s, verdict %s)", tc_.mode.c_str(), tc_.ts_model.c_str(), ts_.trees.size(), ts_.features.size(), ts_.idea.c_str(), ts_.verdict.c_str());
            else LOG("[TREND %s] take/skip model %s NOT loaded (%s) — trading without it", tc_.mode.c_str(), tc_.ts_model.c_str(), ts_.error.c_str());
        }
    }
    bool take_skip_loaded() const { return ts_.ok(); }
    void set_signal_callback(SignalCallback cb) { cb_ = std::move(cb); }
    static bool roll_window_at(int64_t ts_us) { return in_roll_window(ts_us); }   // tests / tooling

    // ── host contract (mirrors OrbStrategy) ──────────────────────────────────
    // Host: is the current trade date a scheduled-release day (calendar: fomc / nfp)? Read by
    // news_break when nb_event_only is set; paper_main / executor_main set it per trade date.
    void set_event_day(bool v, bool fomc = false) { event_day_ = v; fomc_day_ = fomc; }   // fomc: today is an FOMC decision day
    bool fomc_day() const { return fomc_day_; }
    bool event_day() const { return event_day_; }
    void set_event_next_day(bool v, bool fomc = false) { event_next_day_ = v; fomc_next_day_ = fomc; }   // hold_pre_event: tomorrow is fomc/nfp (fomc: an FOMC decision day)
    void set_day_atr(double pts) { day_atr_ = pts; }            // prior-day ATR14 (session_stats), for atr_break
    // VIX regime of the prior close (paper::VixRegime::before(trade date)); known=false = gated holds stay out
    void set_vix(double level, double chg5, double pct, bool known = true, double chg1 = 0.0) { vix_level_ = level; vix_chg5_ = chg5; vix_pct_ = pct; vix_known_ = known; vix_chg1_ = chg1; }
    int  last_units() const { return last_units_; }   // conviction stack of the last hold entry signal (0 = config qty)
    // Size multiplier of the last entry signal (conv_size); 0 = none. Consumed once.
    int  take_size_mult() { const int m = size_mult_; size_mult_ = 0; return m; }
    // prior-session volume profile (read by tests / dashboards)
    double vp_poc() const { return vp_poc_; } double vp_vah() const { return vp_vah_; } double vp_val() const { return vp_val_; } bool vp_ready() const { return vp_ready_; }

    void reset_session() {
        // hold mode: an overnight position is still open at the 18:00 ET rollover — keep the
        // engine's view of it so check_eod() can flatten it at the window end next morning.
        const bool keep_pos = pos_mode() == "hold" && sess_.in_position;
        const int keep_dir = pos_dir_; const int64_t keep_ts = entry_ts_;
        // 18:00 ET rollover: yesterday's RTH becomes "prior day"; overnight tracking restarts.
        // A CME early close (RTH ends 13:00 / 13:15 ET around holidays) is NOT "yesterday": edge_lab's prior day is the last FULL
        // session (src/research/bars.hpp Day::ok, >= 350 RTH bars). Here "full" = RTH traded until at least 15:30 ET — the same
        // days on real data (an early close never reaches 15:30; a mid-day feed gap still yields the real close). Before 2026-11-03
        // the engine rolled the early-close session in, so gap / room_pd / pibs / prng / pret, the gap side of path_dir and
        // gap_or_retest, and every hold filter used it on ~9 sessions a year (E1, 2026-11-02 parity). Only the RTH anchor session
        // is checked; "globex" / "window" sessions keep the old behaviour.
        const bool full_rth = tc_.session != "rth" || rth_last_mod_ >= kFullRthLastMod;
        if (rth_seen_ && !full_rth)
            LOG("[TREND] early-close RTH session (last trade %02d:%02d ET) — kept the previous full session as the prior day",
                rth_last_mod_ / 60, rth_last_mod_ % 60);
        if (rth_seen_ && full_rth) {
            if (have_prev_) { prev2_lo_ = prev_lo_; prev2_close_ = prev_close_; have_prev2_ = true; }
            prev_hi_ = day_hi_; prev_lo_ = day_lo_; prev_close_ = rth_close_; prev_open_ = rth_open_; have_prev_ = true;
            prev_day_ = rth_last_day_;
            close_hist_.push_back(rth_close_); if (close_hist_.size() > 260) close_hist_.pop_front();   // RTH closes, newest last
            if (tc_.mode == "noise_momentum" && nm_today_n_ > 0) {
                nm_hist_.push_back(nm_today_); while ((int)nm_hist_.size() > tc_.nm_days) nm_hist_.pop_front();
            }
        }
        if (tc_.mode == "noise_momentum") { nm_today_.assign(kNmMinutes, -1.0); nm_today_n_ = 0; }
        hold_eod_checked_ = false;
        if (keep_pos) ++hold_sessions_; else hold_sessions_ = 0;
        day_hi_ = std::numeric_limits<double>::lowest(); day_lo_ = std::numeric_limits<double>::max();
        on_hi_ = std::numeric_limits<double>::lowest(); on_lo_ = std::numeric_limits<double>::max(); on_open_ = 0.0;
        rth_seen_ = false; in_rth_ = false; rth_last_mod_ = -1; vwap_pv_ = vwap_v_ = vwap_pv2_ = 0.0; vwap_hist_.clear();
        drive_x_entry_mod_ = -1; drive_x_risk_ = 0; drive_x_stall_done_ = false;
        lf_hi_ = lf_lo_ = lf_prev_c_ = 0; lf_n_ = 0; lf_flow_seen_ = false;
        gr_hi_ = gr_lo_ = 0; gr_n_ = 0; gr_done_ = false; sc_done_ = false;
        gb_hi_ = gb_lo_ = 0; gb_n_ = 0; gb_done_ = false; bdh_hi_ = bdh_lo_ = 0; bdh_n_ = 0; bdh_done_ = false; leg5_n_ = 0; leg5_.mod = -1; mpb_pv_ = mpb_v_ = 0;
        bg_n_ = 0; bg_done_ = false;
        mom_halt_ = false; mp_dir_ = 0; mp_orn_ = 0; mp_gr_done_ = false;
        pd_done_ = false;
        ft_reset(); vl_reset(); wf_reset();
        drive_dir_ = 0; drive_done_ = false; late_armed_ = false; drive_late_i_ = 0; gap_ = 0.0; gap_done_ = false; tod_done_ = false; reenter_dir_ = 0;
        eod_emitted_ = false; entry_ts_ = 0; pos_dir_ = 0;
        td_dir_ = 0; td_done_ = false; vwap_side_ok_ = vwap_side_n_ = 0; fb_dir_ = 0; fb_age_ = 0; cum_delta_ = 0.0; cum_vol_ = 0.0; delta_hist_.clear();
        imb_dir_ = 0; imb_since_ = 0;
        best_px_ = 0.0; thrust_entry_ref_ = 0.0; abs_dir_ = 0; abs_age_ = 0; abs_mid_ = 0.0;
        reset_2809_modes();
        rb_hi_ = std::numeric_limits<double>::lowest(); rb_lo_ = std::numeric_limits<double>::max();
        rb_built_ = rb_done_ = false; rb_used_long_ = rb_used_short_ = false; rb_v_ = rb_bv_ = 0.0;
        ww_[0] = ww_[1] = WwSide{};
        sess_.trades_today = 0; sess_.in_position = false; sess_.risk_halted = false; sess_.halt_reason.clear();
        if (keep_pos) { sess_.in_position = true; pos_dir_ = keep_dir; entry_ts_ = keep_ts; }
        LOG("[TREND %s] Session reset (tf=%dm window %04d-%04d anchor=%s)%s", tc_.mode.c_str(), tc_.tf_min,
            tc_.win_start, tc_.win_end, tc_.session.c_str(), have_prev_ ? "" : " — no prior day yet");
    }
    void halt_trading(const std::string& why) { sess_.risk_halted = true; sess_.halt_reason = why; LOG("[TREND %s] halted: %s", tc_.mode.c_str(), why.c_str()); }
    void unhalt_trading(const std::string& why) { if (!sess_.risk_halted) return; sess_.risk_halted = false; sess_.halt_reason.clear(); LOG("[TREND %s] unhalted: %s", tc_.mode.c_str(), why.c_str()); }
    void seed_trades_today(int n) { sess_.trades_today = n; }
    // Restart recovery (2026-11-05, validation V5): wick_flag's "stop once green" lives in wf_day_pnl_, which only per-trade fills
    // update — after a mid-session restart the host seeds today's realised P&L (the DB, like RiskManager::seed_daily_pnl) so an arm
    // that was already green does not trade again. Call AFTER any session reset / warm-up replay (wf_reset clears it).
    void seed_day_pnl(double pnl) {
        if (tc_.mode != "wick_flag" || std::isnan(pnl)) return;
        wf_day_pnl_ = pnl; wf_green_ = tc_.wf_green_stop && pnl > 0.0;
        if (wf_green_) LOG("[TREND wick_flag] restart: today's realised P&L $%+.2f is green — no new flags today (wf_green_stop)", pnl);
    }
    // wf_pass_usd: closed profit of this evaluation so far (the host's DB sum for the label since cycle_start_epoch). Survives session
    // resets — it is an account figure, not a day figure.
    void seed_pass_pnl(double pnl) {
        if (tc_.mode != "wick_flag" || tc_.wf_pass_usd <= 0.0 || std::isnan(pnl)) return;
        wf_pass_pnl_ = pnl;
        LOG("[TREND wick_flag] pass exit: closed profit $%+.2f of the $%.0f target — $%.2f to go", pnl, tc_.wf_pass_usd, tc_.wf_pass_usd - pnl);
    }
    double pass_pnl() const { return wf_pass_pnl_; }
    // Restart recovery: the host resumed an open paper position from the DB —
    // mirror it so the entry gate, flip-exit and time-stop see the leg.
    void seed_open_position(OrbSignal dir, int64_t entry_ts_us) {
        sess_.in_position = true; pos_dir_ = (dir == OrbSignal::BUY) ? 1 : -1; entry_ts_ = entry_ts_us;
    }
    void notify_trade_filled(OrbSignal, const std::string& reason = "", double pnl_usd = std::nan("")) {
        if (tc_.mode == "mom_dir" && tc_.mom_stop_after_loss && !std::isnan(pnl_usd) && pnl_usd < 0.0) mom_halt_ = true;
        if (tc_.mode == "absorption_zone") az_on_closed(reason);
        if (tc_.mode == "trend_confirm") { tcf_dir_ = 0; tcf_exit_sent_ = false; tcf_trail_on_ = false; }
        if (tc_.mode == "wick_flag") wf_tr_dir_ = 0;   // the wf_trail_r position is closed
        gr_tr_dir_ = 0;                                // the gr_trail_r position is closed
        if (tc_.mode == "wick_flag" && !std::isnan(pnl_usd) && reason.rfind("not_executed", 0) != 0) {
            wf_day_pnl_ += pnl_usd; wf_pass_pnl_ += pnl_usd;
            if (tc_.wf_green_stop && wf_day_pnl_ > 0.0 && !wf_green_)
                LOG("[TREND wick_flag] day green ($%+.2f) — no new flags today (wf_green_stop)", wf_day_pnl_);
            if (tc_.wf_green_stop && wf_day_pnl_ > 0.0) wf_green_ = true;
        }
        // A host release of an entry that never executed gives the trade back to max_daily_trades
        // (emit() counted it on the signal). Only while the engine still holds the leg, so a
        // stray second release cannot undercount.
        if (sess_.in_position && reason.rfind("not_executed", 0) == 0 && sess_.trades_today > 0) {
            --sess_.trades_today;
            LOG("[TREND %s] entry not executed — not counted toward max_daily_trades", tc_.mode.c_str());
        }
        sess_.in_position = false; pos_dir_ = 0; entry_ts_ = 0; hold_sessions_ = 0;
        LOG("[TREND %s] trade closed (%s) trades_today=%d", tc_.mode.c_str(), reason.c_str(), sess_.trades_today);
    }
    const TrendSession& session() const { return sess_; }
    // trend_confirm live status for the manual-signal dashboard (src/paper/signal_publish.hpp).
    // Strategy-side only: book imbalance, liquidity and the broker position are added by the host.
    // stage: outside_window | no_trend | trend | pullback | trigger_ready | in_trade.
    struct TcfStatus {
        bool   ready = false;                 // enough bars for the EMA stack
        std::string stage_flat = "no_trend";  // the stage ignoring the strategy's own position flag (host decides in_trade)
        bool   breakout = false;              // tcf_entry == "breakout"
        int    tf_min = 0; int win_start = 0, win_end = 0; std::string session;
        bool   in_window = false; double price = 0; int bias = 0; std::string stage = "no_trend";
        bool   ema_stack = false, ema_mid_rising = false;
        double er = 0, er_min = 0; bool er_ok = false;
        double slope = 0, slope_min = 0; bool slope_ok = false, vwap_side_ok = false;
        double flow = 0.5, flow_min = 0; bool flow_ok = false;
        double vol_ratio = 0, vol_mult = 0; bool vol_ok = false;   // the FORMING bar (the would-be trigger)
        double delta = 0;                                            // forming bar delta
        double atr = 0, atr_min = 0, atr_max = 0; bool atr_ok = false;
        bool   touched = false; int bars_since_touch = -1, pb_bars = 0; double touch_px = 0;
        double trigger_level = 0, trigger_dist = 0;                  // close beyond this on the next bar close
        double ema_fast = 0, ema_mid = 0, ema_slow = 0, vwap = 0;
        bool   in_position = false; int pos_dir = 0; double entry = 0, stop = 0, best = 0, risk = 0;
        int64_t bars = 0;                                            // tf closes seen (changes on every close)
    };
    // The confirmations exactly as the ENTRY decision saw them (the trigger bar), saved at the signal.
    // The publisher records these for the signal row; tcf_status() after the fill reads a NEW forming
    // bar (volume 0 on the first tick) and misreported vol_ok=false (tcf5_asia, 2026-10-08).
    const TcfStatus* tcf_entry_snapshot() const { return tcf_snap_ok_ ? &tcf_snap_ : nullptr; }
    TcfStatus tcf_status(int64_t now_us) const {
        TcfStatus st;
        st.tf_min = tc_.tf_min; st.win_start = tc_.win_start; st.win_end = tc_.win_end; st.session = tc_.session;
        st.price = last_px_; st.bars = tcf_n_; st.breakout = tc_.tcf_entry == "breakout";
        st.er_min = tc_.tcf_er_min; st.slope_min = tc_.tcf_slope_min; st.flow_min = tc_.tcf_flow_min;
        st.vol_mult = tc_.tcf_vol_mult; st.atr_min = tc_.tcf_min_atr; st.atr_max = tc_.tcf_max_atr; st.pb_bars = tc_.tcf_pb_bars;
        st.ema_fast = tcf_ef_; st.ema_mid = tcf_em_; st.ema_slow = tcf_es_; st.vwap = in_rth_ ? vwap() : 0.0; st.atr = atr_;
        { int h, m; to_et(now_us > 0 ? now_us : last_ts_, h, m); st.in_window = in_window(h * 100 + m); }
        st.in_position = sess_.in_position && tcf_dir_ != 0;
        if (st.in_position) { st.pos_dir = tcf_dir_; st.entry = tcf_entry_; st.stop = tcf_stop_; st.best = tcf_best_; st.risk = tcf_risk_; }
        st.ready = tcf_n_ >= tc_.tcf_ema_mid + 3 && tcf_em_hist_.size() >= 4 && !tf_.empty() && !tcf_bars_.empty();
        if (!st.ready) { st.stage_flat = st.in_window ? "no_trend" : "outside_window"; st.stage = st.in_position ? "in_trade" : st.stage_flat; return st; }
        const double em3 = tcf_em_hist_.front();
        const int stack = (tcf_ef_ > tcf_em_ && tcf_em_ > tcf_es_) ? 1 : (tcf_ef_ < tcf_em_ && tcf_em_ < tcf_es_) ? -1 : 0;
        st.bias = stack != 0 ? stack : (tcf_em_ > em3 ? 1 : tcf_em_ < em3 ? -1 : 0);
        st.ema_stack = stack != 0;
        st.ema_mid_rising = st.bias > 0 ? tcf_em_ > em3 : st.bias < 0 ? tcf_em_ < em3 : false;
        const int dir = st.bias != 0 ? st.bias : 1;
        const Bar& last = tf_.back();
        const TcfConf c = tcf_confirm(last, dir, st.vwap);
        st.er = c.er; st.er_ok = c.er_ok; st.slope = c.slope; st.slope_ok = c.slope_ok; st.vwap_side_ok = c.vwap_side_ok;
        st.flow = c.flow; st.flow_ok = c.flow_ok; st.atr_ok = c.atr_ok;
        if (tf_cur_.mod >= 0) {                       // the forming bar = the would-be trigger bar
            const double avg = avg_vol_prior(20);
            st.vol_ratio = avg > 0 ? tf_cur_.v / avg : 0.0;
            st.vol_ok = !(tc_.tcf_vol_mult > 0 && (avg <= 0 || st.vol_ratio < tc_.tcf_vol_mult));
            st.delta = 2.0 * tf_cur_.bv - tf_cur_.v;
        }
        // pullback: a bar in the last pb_bars (incl. the last closed one) touched EMA-fast while trending
        const size_t m = tcf_bars_.size(); const int P = std::max(1, tc_.tcf_pb_bars);
        for (int k = 0; k < P && (size_t)k < m && (size_t)k < tf_.size(); ++k) {
            const TcfBar& r = tcf_bars_[m - 1 - k];
            if (r.dir == dir && (dir > 0 ? r.touch_long : r.touch_short)) {
                st.touched = true; st.bars_since_touch = k; st.touch_px = dir > 0 ? tf_[tf_.size() - 1 - k].l : tf_[tf_.size() - 1 - k].h; break;
            }
        }
        if (tc_.tcf_entry == "breakout") {
            const int B = tc_.tcf_bo_bars; const size_t n = tf_.size();
            double ext = dir > 0 ? std::numeric_limits<double>::lowest() : std::numeric_limits<double>::max();
            for (size_t k = (n > (size_t)B ? n - B : 0); k < n; ++k) ext = dir > 0 ? std::max(ext, tf_[k].h) : std::min(ext, tf_[k].l);
            st.trigger_level = ext;
        } else st.trigger_level = dir > 0 ? last.h : last.l;
        st.trigger_dist = (st.trigger_level - st.price) * dir;
        const bool trend_ok = tcf_bars_.back().dir == dir && st.ema_stack && st.ema_mid_rising && st.er_ok && st.slope_ok && st.vwap_side_ok;
        if (!st.in_window) st.stage_flat = "outside_window";
        else if (!trend_ok) st.stage_flat = "no_trend";
        else if (tc_.tcf_entry == "breakout") st.stage_flat = (st.flow_ok && st.atr_ok) ? "trigger_ready" : "trend";
        else if (!st.touched) st.stage_flat = "trend";
        else st.stage_flat = (st.flow_ok && st.atr_ok) ? "trigger_ready" : "pullback";
        st.stage = st.in_position ? "in_trade" : st.stage_flat;
        return st;
    }
    // absorption_zone day type: 0 unclassified, 1 Trend, 2 Balance, 3 Neutral; dir = Trend bias (+1/-1)
    int az_daytype() const { return az_daytype_; }
    int az_daytype_dir() const { return az_daytype_dir_; }
    double last_price() const { return last_px_; }
    // Structural stop price of the entry signal just emitted (0 = none) — read by the paper host inside the
    // signal callback; consumed (zeroed) by the read so a later entry never inherits it.
    double take_stop_hint() { const double h = stop_hint_; stop_hint_ = 0.0; return h; }
    // Per-trade stop DISTANCE of the last entry signal (drive_stop_atr); consumed once, 0 = the config's sl_points.
    double take_stop_dist() { const double d = stop_dist_; stop_dist_ = 0.0; return d; }
    // multi: the R target for the entry just signalled (NaN = the config's tp_r; 0 = no target). Consumed.
    double take_tp_r() { const double r = tp_r_next_; tp_r_next_ = std::nan(""); return r; }
    bool is_multi() const { return tc_.mode == "multi"; }
    // the mode that opened the current position (the configured mode unless multi)
    const std::string& pos_mode() const { return tc_.mode == "multi" ? pos_mode_ : tc_.mode; }
    // Absolute target price of the entry signal just emitted (flag_take: pole top + pole; 0 = none / the broker's tp settings); consumed once.
    double take_target_px() { const double x = target_px_; target_px_ = 0.0; return x; }
    // wick_flag hands the live order manager an ABSOLUTE bracket (2026-11-05, validation V5): the research, the replay, the paper
    // broker and /flags all place the stop 1 tick past the wick and the target at trigger ± the pole — anchoring them to the FILL
    // (fill ∓ R, fill ± R·tp_r) moved both by the entry slippage.
    bool absolute_bracket() const { return tc_.mode == "wick_flag" || (tc_.mode == "range_break" && tc_.rb_stop_mid); }
    double orb_high() const { return 0.0; }
    double orb_low()  const { return 0.0; }
    bool   orb_set()  const { return false; }

    // ES (reference) completed 1-minute bar — only rs_continuation uses it.
    void on_reference_bar(int64_t /*ts_us*/, double close) {
        ref_closes_.push_back(close);
        if (ref_closes_.size() > 400) ref_closes_.pop_front();
    }

    // Top of book (bid, bid_size, ask, ask_size). Only book_imbalance decides on it;
    // every mode keeps the latest quote for logging/analysis.
    void on_quote(int64_t ts_us, double bid, int bid_sz, double ask, int ask_sz, double tick = 0.25) {
        q_bid_ = bid; q_ask_ = ask; q_bsz_ = bid_sz; q_asz_ = ask_sz; q_ts_ = ts_us;
        if (tc_.mode != "book_imbalance" || bid <= 0 || ask < bid) return;
        const int n = bid_sz + ask_sz; if (n <= 0) return;
        const double raw = (double)bid_sz / n, spread = (ask - bid) / tick, mid = (bid + ask) / 2.0;
        // bi_invert: a bid-stacked book reads as the SHORT side — fade the displayed size
        // instead of following it. Entry side, hold and the normalised-exit all use `imb`.
        const double imb = tc_.bi_invert ? 1.0 - raw : raw;
        int h, m; to_et(ts_us, h, m); const int hhmm = h * 100 + m;
        const int side = imb >= tc_.bi_min ? 1 : imb <= 1.0 - tc_.bi_min ? -1 : 0;
        if (side != imb_dir_) { imb_dir_ = side; imb_since_ = ts_us; }
        last_px_ = mid; last_ts_ = ts_us;
        if (sess_.in_position) {
            if ((pos_dir_ > 0 && imb <= tc_.bi_exit) || (pos_dir_ < 0 && imb >= 1.0 - tc_.bi_exit))
                emit(OrbSignal::FLATTEN_EOD, mid, "imbalance_normalised");
            return;
        }
        if (side == 0 || ts_us - imb_since_ < (int64_t)tc_.bi_hold_secs * 1'000'000LL) return;
        if (spread > tc_.bi_max_spread_ticks) return;
        if (can_enter(hhmm, side)) emit(side > 0 ? OrbSignal::BUY : OrbSignal::SELL, mid,
                                        tc_.bi_invert ? (side > 0 ? "book_fade_ask" : "book_fade_bid")
                                                      : (side > 0 ? "book_imbalance_bid" : "book_imbalance_ask"));
    }

    void check_eod(int h, int m) {
        int hhmm = h * 100 + m;
        const bool past_end = tc_.win_start <= tc_.win_end ? hhmm >= tc_.win_end
                                                           : (hhmm >= tc_.win_end && hhmm < tc_.win_start);
        if (past_end && sess_.in_position && !eod_emitted_) {
            if (pos_mode() == "hold" && !hold_exit_now()) return;
            eod_emitted_ = true;
            emit(OrbSignal::FLATTEN_EOD, last_px_, "session_end");
        }
    }
    // hold mode, decided ONCE per session at the first window-end minute: exit when the Nth held session ends
    // (hold_days), when the session closed strong (hold_exit_ibs_min) or above the prior close (hold_exit_up_close).
    // A later minute of the same session re-reads the stored decision, so the after-hours tape cannot flip it.
    bool hold_exit_now() {
        if (hold_eod_checked_) return hold_eod_exit_;
        hold_eod_checked_ = true; hold_eod_exit_ = false;
        const int held = hold_sessions_ + 1;                 // sessions this position has been open, this one included
        if (held >= std::max(1, tc_.hold_days)) { hold_eod_exit_ = true; return true; }
        if (tc_.hold_exit_ibs_min > 0.0 && rth_seen_ && day_hi_ > day_lo_) {
            const double ibs = (last_px_ - day_lo_) / (day_hi_ - day_lo_);
            if (pos_dir_ > 0 ? ibs >= tc_.hold_exit_ibs_min : ibs <= 1.0 - tc_.hold_exit_ibs_min) { hold_eod_exit_ = true; return true; }
        }
        if (tc_.hold_exit_up_close && have_prev_ && (pos_dir_ > 0 ? last_px_ > prev_close_ : last_px_ < prev_close_)) { hold_eod_exit_ = true; return true; }
        LOG("[TREND hold] session %d/%d held — keeping the position past the window end", held, tc_.hold_days);
        return false;
    }

    // ── ticks → 1m bars → tf bars → decisions ────────────────────────────────
    void on_tick(const OrbTick& t) {
        int h, m; to_et(t.ts_micros, h, m);
        const int mod = h * 60 + m;
        last_px_ = t.price; last_ts_ = t.ts_micros;
        // session phases (in_rth_ = "inside the anchor session", see TrendConfig::session)
        const bool rth = in_session(mod);
        if (rth && !in_rth_) {            // session start: VWAP + day range + drive/gap state
            in_rth_ = true; rth_seen_ = true; cum_delta_ = 0.0; cum_vol_ = 0.0; delta_hist_.clear(); td_dir_ = 0; td_done_ = false; vwap_side_ok_ = vwap_side_n_ = 0;
            vwap_pv_ = vwap_v_ = vwap_pv2_ = 0.0; vwap_hist_.clear();
            day_hi_ = std::numeric_limits<double>::lowest(); day_lo_ = std::numeric_limits<double>::max();
            rth_open_ = t.price; rth_open_mod_ = mod; rth_open_ts_ = t.ts_micros;
            gap_ = have_prev_ ? (t.price - prev_close_) : 0.0;
            reset_2809_modes();
            if (tc_.mode == "absorption_zone") az_reset_day();
            if (tc_.mode == "trend_confirm") tcf_vw_hist_.clear();
            if (tc_.mode == "vwap_level") vl_reset();
        }
        if (!rth && in_rth_) { in_rth_ = false; finalize_profile(); }
        if (in_window((mod / 60) * 100 + mod % 60) != was_in_window_) { was_in_window_ = !was_in_window_; if (was_in_window_) eod_emitted_ = false; }
        if (rth) {
            vwap_pv_ += t.price * (double)t.size; vwap_v_ += (double)t.size; rth_close_ = t.price;
            rth_last_mod_ = mod;                                              // last RTH minute traded (full-session test in reset_session)
            rth_last_day_ = et_day(t.ts_micros);
            vwap_pv2_ += t.price * t.price * (double)t.size;
            day_hi_ = std::max(day_hi_, t.price); day_lo_ = std::min(day_lo_, t.price);
        } else if (mod >= 18 * 60 || mod < 9 * 60 + 30) {
            on_hi_ = std::max(on_hi_, t.price); on_lo_ = std::min(on_lo_, t.price);
            if (on_open_ <= 0.0 && mod >= 18 * 60) on_open_ = t.price;   // first print of the 18:00 ET session
        }
        // 1m bar
        if (m1_.mod != mod) {
            if (m1_.mod >= 0) on_m1_close(m1_, h, m);
            m1_ = Bar{mod, t.ts_micros, t.price, t.price, t.price, t.price, (double)t.size, t.is_buy ? (double)t.size : 0.0};
        } else {
            m1_.h = std::max(m1_.h, t.price); m1_.l = std::min(m1_.l, t.price); m1_.c = t.price; m1_.v += (double)t.size;
            if (t.is_buy) m1_.bv += (double)t.size;
        }
        if (rth) { cum_delta_ += t.is_buy ? (double)t.size : -(double)t.size; cum_vol_ += (double)t.size; }
        if (tc_.mode == "absorption_zone") {
            az_anchor_tick(t, rth);
            if (sess_.in_position && az_pos_dir_ != 0 && !az_exit_sent_) az_check_exit(t.price);
        }
        if (tc_.mode == "trend_confirm" && sess_.in_position && tcf_dir_ != 0 && !tcf_exit_sent_) tcf_check_exit(t.price);
        if (tc_.mode == "flag_take") ft_on_tick(t, mod);
        if (tc_.mode == "wick_flag") wf_on_tick(t);
        if (tc_.mode == "range_break" && tc_.rb_touch && rth) rb_on_tick(t, mod);
        if (tc_.mode == "vwap_level" && rth && !vl_pend_.empty()) vl_on_tick(t);
    }

private:
    // ── helpers ──────────────────────────────────────────────────────────────
    static void to_et(int64_t us, int& h, int& m) {
        time_t tt = (time_t)(us / 1'000'000LL); struct tm g; gmtime_r(&tt, &g);
        int64_t et = (int64_t)tt - us_et_offset(g) * 3600LL;
        h = (int)((et / 3600) % 24); if (h < 0) h += 24; m = (int)((et % 3600) / 60);
    }
    double vwap() const { return vwap_v_ > 0 ? vwap_pv_ / vwap_v_ : 0.0; }
    bool in_window(int hhmm) const {
        return tc_.win_start <= tc_.win_end ? (hhmm >= tc_.win_start && hhmm < tc_.win_end)
                                            : (hhmm >= tc_.win_start || hhmm < tc_.win_end);   // wraps midnight
    }
    // session membership for the VWAP / delta / session-open anchor
    bool in_session(int mod) const {
        if (tc_.session == "globex") return !(mod >= 17 * 60 && mod < 18 * 60);
        if (tc_.session == "window") return in_window((mod / 60) * 100 + mod % 60);
        return mod >= 9 * 60 + 30 && mod < 16 * 60;                                            // rth
    }
    double atr() const { return atr_; }
    void emit(OrbSignal s, double px, const std::string& why) {
        if ((s == OrbSignal::BUY || s == OrbSignal::SELL) && tc_.mode == "multi" && !cur_mode_.empty()) {
            pos_mode_ = cur_mode_;
            last_units_ = tc_.multi_units(cur_mode_, day_atr_);            // this mode's size in this phase (ATR-scaled if multi_atr_ref)
            if (!(stop_dist_ > 0.0)) stop_dist_ = tc_.multi_stop_for(cur_mode_);
            const double r = tc_.multi_tp_r_for(cur_mode_); tp_r_next_ = r >= 0.0 ? r : std::nan("");
            LOG("[TREND multi] %s → %s: %d contract(s) (base %d, day ATR %.1f, ref %.0f), stop %.2f pts, target %s", cur_mode_.c_str(), s == OrbSignal::BUY ? "LONG" : "SHORT",
                last_units_, tc_.multi_qty(cur_mode_), day_atr_, tc_.multi_atr_ref, stop_dist_, r < 0.0 ? "config tp_r" : r == 0.0 ? "none" : (std::to_string(r) + " R").c_str());
        }
        if (cb_) cb_(s, px, why);
        if (s == OrbSignal::BUY || s == OrbSignal::SELL) {
            sess_.in_position = true; ++sess_.trades_today; pos_dir_ = (s == OrbSignal::BUY) ? 1 : -1; entry_ts_ = last_ts_; best_px_ = px; hold_sessions_ = 0;
            LOG("[TREND %s] %s signal @%.2f (%s) trades_today=%d", tc_.mode.c_str(), s == OrbSignal::BUY ? "LONG" : "SHORT", px, why.c_str(), sess_.trades_today);
        }
    }
    bool can_enter(int hhmm, int dir) const {
        if (sess_.in_position || sess_.risk_halted) return false;
        if (!in_window(hhmm)) return false;
        if (sess_.trades_today >= risk_.max_daily_trades) return false;
        if (!vix_gate_ok(tc_.vix_min, tc_.vix_rise_min, tc_.vix_pct_min, tc_.vix_any, tc_.mode.c_str())) return false;   // generic VIX entry gate
        if (tc_.vix_chg1_max < 0.0 && (!vix_known_ || vix_chg1_ > tc_.vix_chg1_max)) return false;                       // VIX fell enough yesterday
        if (tc_.skip_fomc_day && fomc_day_) return false;                                                               // FOMC decision day
        if (dir > 0 && !tc_.allow_longs) return false;
        if (dir < 0 && !tc_.allow_shorts) return false;
        if (tc_.htf_tf_min > 0) {                 // higher-timeframe alignment gate
            if (htf_ema_ <= 0 || htf_n_ < tc_.htf_ema) return false;
            if (dir > 0 && htf_close_ <= htf_ema_) return false;
            if (dir < 0 && htf_close_ >= htf_ema_) return false;
        }
        return true;
    }

    // ── wick_flag (see TrendConfig::wf_tfs) — mirrors research/programs/flag_wickentry.cpp, entry W2, exit "measured move" ──
    struct WfBar { double o, h, l, c; };
public:
    // The measurements of the flag behind the latest wick_flag entry (research only: research/programs/wick_flag_replay.cpp `feat`;
    // nothing in the trading path reads it). straight = |close − 09:30 open| ÷ session range; vwap_dist and risk_x_bar in units of the
    // chart's average bar; pull / flag_range ÷ the pole; wick ÷ the wick candle's range; close_pos = close inside it (1 = trade-side end).
    struct WfFeat { int tf = 0, mm = 0, pole_bars = 0, flag_bars = 0; double pole_x_bar = 0, pull = 0, flag_range = 0, wick = 0, close_pos = 0,
                    pole_up = 0, straight = 0, vwap_dist = 0, risk_x_bar = 0;
                    double flag_ext = 0, avg_bar = 0, pole = 0; };   // absolute: the flag's extreme against the trade, the bar, the pole (pts)
    const WfFeat& wf_last_feat() const { return wf_last_feat_; }
private:
    struct WfChart { int tf = 1; std::vector<WfBar> b; int nd = 0; bool pend = false; int dir = 0; double trig = 0, stop = 0, M = 0, lim = 0; int64_t until_us = 0;
                    int conf_mod = -1;   // wf_confirm: the minute-of-day of the 1-minute bar in which the trigger traded (-1 = not touched)
                    int last_reg[2] = {-1, -1}; struct WfFeat feat; };   // pole-top chart bar of the latest flag registered per side (0 bull, 1 bear) — wf_first_pb
    void wf_reset() {
        wf_charts_.clear();
        for (size_t p = 0; p < tc_.wf_tfs.size();) {
            size_t q = tc_.wf_tfs.find(',', p); if (q == std::string::npos) q = tc_.wf_tfs.size();
            const int tf = std::atoi(tc_.wf_tfs.substr(p, q - p).c_str()); if (tf >= 1 && tf <= 60) { WfChart c; c.tf = tf; wf_charts_.push_back(c); }
            p = q + 1;
        }
        wf_so_ = 0; wf_hi_ = -1e18; wf_lo_ = 1e18; wf_pv_ = wf_vv_ = 0; wf_last_mm_ = -1; wf_day_pnl_ = 0; wf_green_ = false; wf_news_day_ = -1; wf_gapmax_day_ = -1; wf_skips_ = 0;
    }
    // ET calendar day number (days since 1970-01-01 of the ET wall-clock date)
    static int64_t et_day(int64_t us) {
        time_t tt = (time_t)(us / 1'000'000LL); struct tm g; gmtime_r(&tt, &g);
        const int64_t et = (int64_t)tt - us_et_offset(g) * 3600LL;
        return et >= 0 ? et / 86400 : (et - 86399) / 86400;
    }
    // wf_skip_news file(s) → sorted ET wall-clock minutes (et_day × 1440 + minute of day). A comma-separated list (2026-11-09: earnings
    // + config/skip_days/cpi.txt); each file is read independently — an unreadable one is logged and skipped, the others still apply.
    // Re-read only when a file's mtime (or readability) changed.
    void wf_load_news() {
        std::vector<std::string> paths;
        for (size_t p = 0; p <= tc_.wf_skip_news.size();) {
            size_t q = tc_.wf_skip_news.find(',', p); if (q == std::string::npos) q = tc_.wf_skip_news.size();
            std::string x = tc_.wf_skip_news.substr(p, q - p);
            while (!x.empty() && x.front() == ' ') x.erase(x.begin()); while (!x.empty() && x.back() == ' ') x.pop_back();
            if (!x.empty()) paths.push_back(x);
            p = q + 1;
        }
        std::vector<time_t> sig;
        for (const auto& pth : paths) { struct stat st{}; sig.push_back(::stat(pth.c_str(), &st) == 0 ? st.st_mtime : (time_t)-1); }
        if (wf_news_loaded_ && sig == wf_news_sig_) return;   // unchanged
        wf_news_loaded_ = true; wf_news_sig_ = sig; wf_news_.clear();
        for (const auto& pth : paths) {
            std::FILE* f = std::fopen(pth.c_str(), "r");
            if (!f) { LOG("[TREND %s] wf_skip_news %s NOT readable — skipped (other files still apply)", tc_.mode.c_str(), pth.c_str()); continue; }
            char line[256]; size_t bad = 0, n = 0;
            while (std::fgets(line, sizeof line, f)) {
                if (line[0] == '#' || line[0] == '\n' || line[0] == '\r') continue;
                int y, mo, d, h, mi;
                if (std::sscanf(line, "%d-%d-%d %d:%d", &y, &mo, &d, &h, &mi) != 5 || mo < 1 || mo > 12 || d < 1 || d > 31 || h < 0 || h > 23 || mi < 0 || mi > 59) { ++bad; continue; }
                struct tm t{}; t.tm_year = y - 1900; t.tm_mon = mo - 1; t.tm_mday = d;
                wf_news_.push_back((int64_t)(timegm(&t) / 86400) * 1440 + h * 60 + mi); ++n;
            }
            std::fclose(f);
            LOG("[TREND %s] wf_skip_news %s: %zu release times (%zu unreadable lines skipped)", tc_.mode.c_str(), pth.c_str(), n, bad);
        }
        std::sort(wf_news_.begin(), wf_news_.end());
    }
    bool wf_news_between(int64_t from_min, int64_t to_min) const {   // any release in [from, to)
        auto it = std::lower_bound(wf_news_.begin(), wf_news_.end(), from_min);
        return it != wf_news_.end() && *it < to_min;
    }
    public: size_t wf_news_count() const { return wf_news_.size(); } private:
    // wf_gap_max_file → {ET day: max gap in points}. Re-read only when the file's mtime (or readability) changed.
    void wf_load_gapmax() {
        struct stat st{}; const time_t sig = ::stat(tc_.wf_gap_max_file.c_str(), &st) == 0 ? st.st_mtime : (time_t)-1;
        if (wf_gapmax_loaded_ && sig == wf_gapmax_sig_) return;
        wf_gapmax_loaded_ = true; wf_gapmax_sig_ = sig; wf_gapmax_.clear();
        std::FILE* f = std::fopen(tc_.wf_gap_max_file.c_str(), "r");
        if (!f) { LOG("[TREND %s] wf_gap_max_file %s NOT readable — no flags until it is", tc_.mode.c_str(), tc_.wf_gap_max_file.c_str()); return; }
        char line[256]; size_t bad = 0;
        while (std::fgets(line, sizeof line, f)) {
            if (line[0] == '#' || line[0] == '\n' || line[0] == '\r') continue;
            int y, mo, d; double pts;
            if (std::sscanf(line, "%d-%d-%d,%lf", &y, &mo, &d, &pts) != 4 || mo < 1 || mo > 12 || d < 1 || d > 31 || !(pts > 0.0)) { ++bad; continue; }
            struct tm t{}; t.tm_year = y - 1900; t.tm_mon = mo - 1; t.tm_mday = d;
            wf_gapmax_[(int64_t)(timegm(&t) / 86400)] = pts;
        }
        std::fclose(f);
        LOG("[TREND %s] wf_gap_max_file %s: %zu sessions (%zu unreadable lines skipped)", tc_.mode.c_str(), tc_.wf_gap_max_file.c_str(), wf_gapmax_.size(), bad);
    }
    // wf_ahead_file → {ET day: (level, band in points)}. Re-read only when the file's mtime (or readability) changed.
    void wf_load_ahead() {
        struct stat st{}; const time_t sig = ::stat(tc_.wf_ahead_file.c_str(), &st) == 0 ? st.st_mtime : (time_t)-1;
        if (wf_ahead_loaded_ && sig == wf_ahead_sig_) return;
        wf_ahead_loaded_ = true; wf_ahead_sig_ = sig; wf_ahead_.clear();
        std::FILE* f = std::fopen(tc_.wf_ahead_file.c_str(), "r");
        if (!f) { LOG("[TREND %s] wf_ahead_file %s NOT readable — no level-ahead skip until it is", tc_.mode.c_str(), tc_.wf_ahead_file.c_str()); return; }
        char line[256]; size_t bad = 0;
        while (std::fgets(line, sizeof line, f)) {
            if (line[0] == '#' || line[0] == '\n' || line[0] == '\r') continue;
            int y, mo, d; double lvl, band;
            if (std::sscanf(line, "%d-%d-%d,%lf,%lf", &y, &mo, &d, &lvl, &band) != 5 || mo < 1 || mo > 12 || d < 1 || d > 31 || !(lvl > 0.0) || !(band > 0.0)) { ++bad; continue; }
            struct tm t{}; t.tm_year = y - 1900; t.tm_mon = mo - 1; t.tm_mday = d;
            wf_ahead_[(int64_t)(timegm(&t) / 86400)] = {lvl, band};
        }
        std::fclose(f);
        LOG("[TREND %s] wf_ahead_file %s: %zu sessions (%zu unreadable lines skipped)", tc_.mode.c_str(), tc_.wf_ahead_file.c_str(), wf_ahead_.size(), bad);
    }
    // wf_straight_file → {ET day: minimum straightness}. Re-read only when the file's mtime (or readability) changed.
    void wf_load_straight() {
        struct stat st{}; const time_t sig = ::stat(tc_.wf_straight_file.c_str(), &st) == 0 ? st.st_mtime : (time_t)-1;
        if (wf_strmin_loaded_ && sig == wf_strmin_sig_) return;
        wf_strmin_loaded_ = true; wf_strmin_sig_ = sig; wf_strmin_.clear();
        std::FILE* f = std::fopen(tc_.wf_straight_file.c_str(), "r");
        if (!f) { LOG("[TREND %s] wf_straight_file %s NOT readable — every flag is skipped until it is", tc_.mode.c_str(), tc_.wf_straight_file.c_str()); return; }
        char line[256]; size_t bad = 0;
        while (std::fgets(line, sizeof line, f)) {
            if (line[0] == '#' || line[0] == '\n' || line[0] == '\r') continue;
            int y, mo, d; double v;
            if (std::sscanf(line, "%d-%d-%d,%lf", &y, &mo, &d, &v) != 4 || mo < 1 || mo > 12 || d < 1 || d > 31 || !(v > -1.0 && v < 1.0)) { ++bad; continue; }
            struct tm t{}; t.tm_year = y - 1900; t.tm_mon = mo - 1; t.tm_mday = d;
            wf_strmin_[(int64_t)(timegm(&t) / 86400)] = v;
        }
        std::fclose(f);
        LOG("[TREND %s] wf_straight_file %s: %zu sessions (%zu unreadable lines skipped)", tc_.mode.c_str(), tc_.wf_straight_file.c_str(), wf_strmin_.size(), bad);
    }
    // wf_straight_file: nullptr = the flag may be taken (v = its straightness, lim = the session's minimum); else why it is skipped
    const char* wf_straight_check(int dir, int64_t ts_us, double& v, double& lim) {
        v = 0.0; lim = 0.0; wf_load_straight();
        const auto it = wf_strmin_.find(et_day(ts_us));
        if (it == wf_strmin_.end()) return "no minimum for this session in the file";
        lim = it->second;
        const int64_t now = ts_us / 60'000'000LL; const int N = std::max(2, tc_.wf_straight_bars);
        int e = (int)wf_m1c_.size(); while (e > 0 && wf_m1c_[e - 1].first >= now) --e;      // bars that started before the entry minute
        if (e < N) return "too few 1-minute bars";
        if (wf_m1c_[e - N].first < now - (N + 15) || wf_m1c_[e - 1].first < now - 3) return "gaps in the 1-minute bars";
        double path = 0.0; for (int i = e - N + 1; i < e; ++i) path += std::fabs(wf_m1c_[i].second - wf_m1c_[i - 1].second);
        if (!(path > 0.0)) return "no movement in the window";
        v = dir * (wf_m1c_[e - 1].second - wf_m1c_[e - N].second) / path;
        return v > lim ? nullptr : "path not straight enough";
    }
    // a completed 1-minute bar of the NY session (09:30-15:59): build every chart, then look for a wick candle on each chart that closed
    void wf_on_m1(const Bar& b) {
        if (!tc_.wf_straight_file.empty()) {                               // every hour: the window of an early flag reaches the pre-market
            wf_m1c_.emplace_back(b.ts / 60'000'000LL, b.c); if (wf_m1c_.size() > 600) wf_m1c_.pop_front();
        }
        const int s0 = tc_.wf_sess_start / 100 * 60 + tc_.wf_sess_start % 100;   // the flag session's first minute (default 09:30)
        const int mm = (b.mod - s0 + 1440) % 1440;                        // session minute of the bar's START (research tday_min − 930)
        if (mm >= tc_.wf_sess_len) return;
        if (mm <= wf_last_mm_) wf_reset();                                // a new session without the 18:00 reset (replays / gaps)
        if (wf_charts_.empty()) { const double dp = wf_day_pnl_; const bool g = wf_green_; const int sk = wf_skips_; wf_reset(); wf_day_pnl_ = dp; wf_green_ = g; wf_skips_ = sk; }
        const int64_t m0_us = b.ts / 60'000'000LL * 60'000'000LL;          // the bar's minute (Bar::ts = its first tick)
        if (wf_so_ <= 0) wf_so_ = b.o;
        wf_last_mm_ = mm;
        wf_hi_ = std::max(wf_hi_, b.h); wf_lo_ = std::min(wf_lo_, b.l);
        wf_pv_ += (b.h + b.l + b.c) / 3.0 * b.v; wf_vv_ += b.v;
        const double vw = wf_vv_ > 0 ? wf_pv_ / wf_vv_ : b.c;
        const int D = b.c > wf_so_ ? 1 : b.c < wf_so_ ? -1 : 0;
        bool ctx = D != 0 && (b.c - vw) * D > 0 && wf_hi_ > wf_lo_ && std::fabs(b.c - wf_so_) / (wf_hi_ - wf_lo_) >= tc_.wf_straight;
        if (tc_.wf_gap && !(have_prev_ && D * (wf_so_ - prev_close_) > 0.0)) ctx = false;   // only flags on the gap's side
        if (wf_news_day_ < 0 && !tc_.wf_skip_news.empty()) {              // once per session: was there a release since the prior close?
            wf_load_news();                                               // re-read only when the file changed (daily refresh)
            const int64_t today = et_day(b.ts);
            wf_news_day_ = have_prev_ && prev_day_ > 0 && wf_news_between(prev_day_ * 1440 + 960, today * 1440 + 570) ? 1 : 0;
            if (wf_news_day_ == 1) LOG("[TREND wick_flag] release since the prior close (wf_skip_news) — no flags this session");
        }
        if (wf_news_day_ == 1) ctx = false;
        if (wf_gapmax_day_ < 0 && !tc_.wf_gap_max_file.empty()) {         // once per session: is the opening gap under the session's limit?
            wf_load_gapmax();
            const auto it = wf_gapmax_.find(et_day(b.ts));
            if (!have_prev_ || it == wf_gapmax_.end()) {
                wf_gapmax_day_ = 1;
                LOG("[TREND wick_flag] wf_gap_max_file: %s — no flags this session", have_prev_ ? "no limit for this session in the file" : "no prior session");
            } else {
                const double g = std::fabs(wf_so_ - prev_close_);
                wf_gapmax_day_ = g < it->second ? 0 : 1;
                LOG("[TREND wick_flag] opening gap %.2f pts vs the session's limit %.2f (wf_gap_max_file) — %s", g, it->second, wf_gapmax_day_ ? "no flags this session" : "flags allowed");
            }
        }
        if (wf_gapmax_day_ == 1) ctx = false;
        wf_cur_.straight = wf_hi_ > wf_lo_ ? std::fabs(b.c - wf_so_) / (wf_hi_ - wf_lo_) : 0.0; wf_cur_.vwap_dist = D * (b.c - vw); wf_cur_.mm = mm;
        for (WfChart& c : wf_charts_) {
            if (mm % c.tf == 0 || c.b.empty()) c.b.push_back({b.o, b.h, b.l, b.c});
            else { WfBar& z = c.b.back(); z.h = std::max(z.h, b.h); z.l = std::min(z.l, b.l); z.c = b.c; }
            if (c.pend && m0_us + 60'000'000LL >= c.until_us) c.pend = false;               // the order's window (2 chart bars) is over
            if ((mm + 1) % c.tf) continue;                                                // this chart's bar is not complete
            if (sess_.in_position || c.nd >= 5 || mm < tc_.wf_from || mm >= tc_.wf_to || !ctx) continue;
            if (wf_green_ || c.pend) continue;
            wf_scan(c, D, m0_us);
        }
    }
    void wf_scan(WfChart& c, int D, int64_t m0_us) {
        const auto& v = c.b; const int q = (int)v.size() - 1; if (q < 6) return;
        double ar = 0; for (int r = 0; r <= q; ++r) ar += v[r].h - v[r].l; ar /= q + 1;
        for (int F = 2; F <= tc_.wf_flag_bars; ++F) {
            const int h = q - F; if (h < 3) break;
            const double H = D > 0 ? v[h].h : v[h].l; bool ok = true;
            for (int r = h + 1; r <= q; ++r) if (D > 0 ? v[r].h > H : v[r].l < H) { ok = false; break; }
            if (!ok) continue;
            int l = -1; double L = D > 0 ? 1e18 : -1e18;
            for (int r = std::max(0, h - tc_.wf_pole_bars); r <= h - 3; ++r) if (D > 0 ? v[r].l < L : v[r].h > L) { L = D > 0 ? v[r].l : v[r].h; l = r; }
            if (l < 0) continue;
            for (int r = l; r <= h; ++r) if (D > 0 ? (v[r].l < L || v[r].h > H) : (v[r].h > L || v[r].l < H)) ok = false;
            if (!ok) continue;
            const double M = D * (H - L); if (M < tc_.wf_pole_x * ar || M <= 0) continue;
            int up = 0; for (int r = l; r <= h; ++r) if (D * (v[r].c - v[r].o) > 0) ++up;
            if (up < tc_.wf_pole_up * (h - l + 1)) continue;
            double FH = -1e18, FL = 1e18; for (int r = h + 1; r <= q; ++r) { FH = std::max(FH, v[r].h); FL = std::min(FL, v[r].l); }
            const double pull = std::fabs(D > 0 ? H - FL : FH - H);
            if (pull < tc_.wf_pull_lo * M || pull > tc_.wf_pull_hi * M || FH - FL > tc_.wf_flag_range * M) continue;
            const WfBar& w = v[q]; const double rg = w.h - w.l; if (rg <= 0) continue;
            const double wk = D > 0 ? std::min(w.o, w.c) - w.l : w.h - std::max(w.o, w.c);
            const double pos = D > 0 ? (w.c - w.l) / rg : (w.h - w.c) / rg;
            if (wk < tc_.wf_wick * rg || pos < tc_.wf_pos) continue;
            const int side = D > 0 ? 0 : 1, prev = c.last_reg[side]; c.last_reg[side] = h;   // a flag is keyed by its pole top bar h
            if (tc_.wf_first_pb) {                                                         // the leg starts at the session extreme against D
                int ext = 0; for (int r = 1; r <= q; ++r) if (D > 0 ? v[r].l <= v[ext].l : v[r].h >= v[ext].h) ext = r;
                if (prev >= 0 && prev != h && prev >= ext) {                              // an EARLIER flag (other pole) on this leg
                    LOG("[TREND wick_flag] %s %dm %s flag skipped — not the first pullback of the leg (wf_first_pb)",
                                       ft_stamp().c_str(), c.tf, D > 0 ? "bull" : "bear"); return; }
            }
            wf_cur_.tf = c.tf; wf_cur_.pole_bars = h - l + 1; wf_cur_.flag_bars = q - h; wf_cur_.pole_x_bar = M / ar; wf_cur_.pull = pull / M;
            wf_cur_.flag_range = (FH - FL) / M; wf_cur_.wick = wk / rg; wf_cur_.close_pos = pos; wf_cur_.pole_up = (double)up / (h - l + 1);
            wf_cur_.risk_x_bar = (rg + 0.5) / ar; wf_cur_.vwap_dist /= ar; wf_cur_.flag_ext = D > 0 ? FL : FH; wf_cur_.avg_bar = ar; wf_cur_.pole = M;
            c.feat = wf_cur_;
            c.pend = true; c.dir = D; c.M = M; c.stop = D > 0 ? w.l - 0.25 : w.h + 0.25; c.trig = D > 0 ? w.h + 0.25 * tc_.wf_trig_ticks : w.l - 0.25 * tc_.wf_trig_ticks;
            c.conf_mod = -1;
            c.until_us = m0_us + (int64_t)(2 * c.tf) * 60'000'000LL;                       // research: 1m bars starting before t + 2·tf minutes
            c.lim = 0.0;
            if (tc_.wf_entry == "wickmid") c.lim = std::round((w.h + w.l) / 2.0 * 4.0) / 4.0;
            else if (tc_.wf_entry == "flagmid") {
                const double fx = D > 0 ? FL : FH;                                         // the flag's extreme against the trade
                c.lim = std::round((H + fx) / 2.0 * 4.0) / 4.0; c.stop = fx - D * 0.25;
            }
            if (c.lim > 0.0 && !(D > 0 ? (c.lim > c.stop && c.lim < c.trig) : (c.lim < c.stop && c.lim > c.trig))) c.pend = false;   // no room
            LOG("[TREND wick_flag] %s %dm %s flag · pole %.2f→%.2f (%.2f pts, %.1f× bar) · wick candle %.2f-%.2f → stop order %.2f, stop %.2f, target %.2f",
                ft_stamp().c_str(), c.tf, D > 0 ? "bull" : "bear", L, H, M, M / ar, w.l, w.h, c.trig, c.stop, c.trig + D * M);
            return;                                                                        // the first valid flag length decides (research `done`)
        }
    }
    void wf_on_tick(const OrbTick& t) {
        for (WfChart& c : wf_charts_) {
            if (!c.pend) continue;
            if (t.ts_micros >= c.until_us) { c.pend = false; continue; }
            double fill = c.trig;
            if (c.lim > 0.0) {                                                               // pullback entry: limit inside the flag
                if (c.dir > 0 ? t.price >= c.trig : t.price <= c.trig) { c.pend = false; continue; }   // the break came first: no pullback
                if (c.dir > 0 ? t.price > c.lim : t.price < c.lim) continue;
                fill = c.lim;
            } else {
                if (c.dir > 0 ? t.price <= c.stop : t.price >= c.stop) { c.pend = false; continue; }   // the wick gave way first
                if (c.dir > 0 ? t.price < c.trig : t.price > c.trig) continue;
                if (tc_.wf_confirm) {                                                         // wait for this minute's close
                    if (c.conf_mod < 0) { int th, tm; to_et(t.ts_micros, th, tm); c.conf_mod = th * 60 + tm; }
                    continue;
                }
            }
            if (wf_take(c, fill, t.ts_micros)) return;
        }
    }
    // wf_trail_r: ratchet the stop at a completed 1-minute bar (the bar's full high / low, the entry bar included — as the research
    // replay wick_flag_replay TRAIL_R does)
    void wf_trail_m1(const Bar& b) {
        if (tc_.wf_trail_r <= 0.0 || wf_tr_dir_ == 0) return;
        if (!sess_.in_position) { wf_tr_dir_ = 0; return; }
        wf_tr_best_ = wf_tr_dir_ > 0 ? std::max(wf_tr_best_, b.h) : std::min(wf_tr_best_, b.l);
        const double ns = wf_tr_best_ - wf_tr_dir_ * tc_.wf_trail_r * wf_tr_R_;
        if (wf_tr_dir_ > 0 ? ns > wf_tr_stop_ : ns < wf_tr_stop_) {
            wf_tr_stop_ = ns;
            LOG("[TREND wick_flag] trail: best %.2f → stop %.2f (%.2f R behind)", wf_tr_best_, wf_tr_stop_, tc_.wf_trail_r);
        }
    }
    // gr_trail_r: the same ratchet for gap_or_retest, armed only once the trade is gr_trail_r × R in favour (the research re-walk:
    // research/programs/gor_trail_drawdown.py walk()); called for every completed 1-minute bar AFTER the signal bar
    void gr_trail_m1(const Bar& b) {
        if (tc_.gr_trail_r <= 0.0 || gr_tr_dir_ == 0) return;
        if (!sess_.in_position) { gr_tr_dir_ = 0; return; }
        gr_tr_best_ = gr_tr_dir_ > 0 ? std::max(gr_tr_best_, b.h) : std::min(gr_tr_best_, b.l);
        const double k = tc_.gr_trail_r * gr_tr_R_;
        if (gr_tr_dir_ * (gr_tr_best_ - gr_tr_ent_) < k) return;
        const double ns = gr_tr_best_ - gr_tr_dir_ * k;
        if (!gr_tr_armed_ || (gr_tr_dir_ > 0 ? ns > gr_tr_stop_ : ns < gr_tr_stop_)) {
            gr_tr_stop_ = ns; gr_tr_armed_ = true;
            LOG("[TREND gap_or_retest] trail: best %.2f → stop %.2f (%.2f R behind, entry %.2f)", gr_tr_best_, gr_tr_stop_, tc_.gr_trail_r, gr_tr_ent_);
        }
    }
    // signed efficiency of the last gr_path_n one-minute closes (the signal bar's last minute included); NaN = fewer than 10 closes
    double gr_path_eff(int dir) const {
        if (m1_hist_.empty()) return std::nan("");
        const int64_t from = m1_hist_.back().ts - (int64_t)(tc_.gr_path_n - 1) * 60'000'000LL - 30'000'000LL;
        size_t k0 = m1_hist_.size(); while (k0 > 0 && m1_hist_[k0 - 1].ts >= from) --k0;
        if (m1_hist_.size() - k0 < 10) return std::nan("");
        double path = 0; for (size_t k = k0 + 1; k < m1_hist_.size(); ++k) path += std::fabs(m1_hist_[k].c - m1_hist_[k - 1].c);
        return path > 0 ? dir * (m1_hist_.back().c - m1_hist_[k0].c) / path : std::nan("");
    }
    public:
    // gap_or_retest's trailing stop for the open position (gr_trail_r > 0); NaN = not armed (use the normal bracket)
    double gr_trail_stop() const { return (tc_.gr_trail_r > 0.0 && gr_tr_dir_ != 0 && gr_tr_armed_ && sess_.in_position) ? gr_tr_stop_ : std::nan(""); }
    bool gr_trail_on() const { return tc_.mode == "gap_or_retest" && tc_.gr_trail_r > 0.0; }
    // the strategy's trailing stop for the open wick_flag position (wf_trail_r > 0); NaN = no trail (use the normal bracket)
    double wf_trail_stop() const { return (tc_.wf_trail_r > 0.0 && wf_tr_dir_ != 0 && sess_.in_position) ? wf_tr_stop_ : std::nan(""); }
    bool wf_trail_on() const { return tc_.mode == "wick_flag" && tc_.wf_trail_r > 0.0; }
    private:
    // the confirmation check, run on every completed 1-minute bar before the flag scan (wf_confirm)
    void wf_confirm_m1(const Bar& b) {
        for (WfChart& c : wf_charts_) {
            if (!c.pend || c.conf_mod < 0 || b.mod != c.conf_mod) continue;
            if (c.dir > 0 ? b.c > c.trig : b.c < c.trig) { if (wf_take(c, b.c, b.ts)) return; }
            else c.pend = false;                                                               // closed back inside: no entry
        }
    }
    // shared fill: the one-position / green / window checks, R, the absolute bracket and the signal (true = the signal went out or the
    // flag was consumed)
    bool wf_take(WfChart& c, double fill, int64_t ts_us) {
        {
            if (sess_.in_position || wf_green_) { c.pend = false; return false; }
            int eh, em; to_et(ts_us, eh, em);
            if (!can_enter(eh * 100 + em, c.dir)) { c.pend = false; return false; }
            const double R = c.dir * (fill - c.stop);
            for (WfChart& o : wf_charts_) o.pend = false;
            if (!(R > 0.25)) return true;
            if (sess_.trades_today + wf_skips_ >= risk_.max_daily_trades) return true;                 // skipped flags used the day's count
            if (tc_.wf_pass_usd > 0.0 && wf_pass_pnl_ >= tc_.wf_pass_usd) {
                LOG("[TREND wick_flag] evaluation target reached (closed $%+.2f >= $%.0f) — no new flags (wf_pass_usd)", wf_pass_pnl_, tc_.wf_pass_usd);
                return true;
            }
            if (tc_.wf_max_stop_pts > 0.0 && R > tc_.wf_max_stop_pts + 1e-9) {
                ++wf_skips_;
                LOG("[TREND wick_flag] SKIP: stop %.2f pts from the entry > wf_max_stop_pts %.2f — flag not taken (%d + %d skipped of %d today)",
                    R, tc_.wf_max_stop_pts, sess_.trades_today, wf_skips_, risk_.max_daily_trades);
                return true;
            }
            if (!tc_.wf_ahead_file.empty()) {
                wf_load_ahead(); const int64_t dk = et_day(ts_us); const auto it = wf_ahead_.find(dk);
                if (it == wf_ahead_.end()) {
                    if (wf_ahead_warn_ != dk) { wf_ahead_warn_ = dk; LOG("[TREND wick_flag] wf_ahead_file: no line for this session — no level-ahead skip today"); }
                } else {
                    const double dist = c.dir * (it->second.first - fill);
                    if (dist > 1e-9 && dist <= it->second.second + 1e-9) {
                        ++wf_skips_;
                        LOG("[TREND wick_flag] SKIP: level %.2f is %.2f pts ahead of the entry %.2f (band %.2f, wf_ahead_file) — flag not taken (%d + %d skipped of %d today)",
                            it->second.first, dist, fill, it->second.second, sess_.trades_today, wf_skips_, risk_.max_daily_trades);
                        return true;
                    }
                }
            }
            if (!tc_.wf_straight_file.empty()) {
                double v, lim; const char* why = wf_straight_check(c.dir, ts_us, v, lim);
                if (why) {
                    ++wf_skips_;
                    LOG("[TREND wick_flag] SKIP: %s (straightness %.3f over %d bars, minimum %.3f, wf_straight_file) — flag not taken (%d + %d skipped of %d today)",
                        why, v, tc_.wf_straight_bars, lim, sess_.trades_today, wf_skips_, risk_.max_daily_trades);
                    return true;
                }
                LOG("[TREND wick_flag] straightness %.3f over %d bars > minimum %.3f (wf_straight_file) — flag allowed", v, tc_.wf_straight_bars, lim);
            }
            wf_last_feat_ = c.feat;
            const double tk = tc_.wf_tgt_k > 0.0 ? tc_.wf_tgt_k : 1.0;
            ++c.nd; stop_dist_ = R; stop_hint_ = c.stop; target_px_ = c.trig + c.dir * tk * c.M; tp_r_next_ = c.dir * (target_px_ - fill) / R;
            if (tc_.wf_trail_r > 0.0) {   // trail, no target: the host reads wf_trail_stop()
                target_px_ = 0.0; tp_r_next_ = 0.0;
                wf_tr_dir_ = c.dir; wf_tr_ent_ = fill; wf_tr_R_ = R; wf_tr_best_ = fill; wf_tr_stop_ = c.stop;
            }
            last_units_ = 0;
            if (tc_.wf_risk_usd > 0.0 && risk_.point_value > 0.0) {
                const int cap = risk_.qty_max > 0 ? risk_.qty_max : 100;
                last_units_ = std::max(1, std::min(cap, (int)std::lround(tc_.wf_risk_usd / (R * risk_.point_value))));
                LOG("[TREND wick_flag] risk sizing: $%.0f at a %.2f-pt stop → %d contract(s)", tc_.wf_risk_usd, R, last_units_);
            }
            if (tc_.wf_pass_usd > 0.0 && tc_.wf_trail_r <= 0.0 && risk_.point_value > 0.0) {   // the evaluation's pass exit
                const int q = last_units_ > 0 ? last_units_ : std::max(1, risk_.qty);
                const double tick = 0.25;   // NQ / MNQ
                const double raw = fill + c.dir * ((tc_.wf_pass_usd - wf_pass_pnl_) / (risk_.point_value * q) + tc_.wf_pass_pad_pts);
                const double ppx = (c.dir > 0 ? std::ceil(raw / tick - 1e-9) : std::floor(raw / tick + 1e-9)) * tick;
                if (c.dir * (ppx - fill) < c.dir * (target_px_ - fill)) {
                    LOG("[TREND wick_flag] pass exit: target %.2f → %.2f ($%.2f to go at %d contract(s), flag target %.2f)", target_px_, ppx,
                        tc_.wf_pass_usd - wf_pass_pnl_, q, target_px_);
                    target_px_ = ppx; tp_r_next_ = c.dir * (target_px_ - fill) / R;
                }
            }
            if (day_atr_ > 0.0 && wf_so_ > 0.0) {   // forward read (2026-11-09, flag_roc.py roc_open: ≥ 0.26 ATR in the trade's direction = the strong third)
                const double mo = c.dir * (fill - wf_so_) / day_atr_;
                LOG("[TREND wick_flag] read: move since the open %+.2f ATR in the trade's direction (%s) — information only", mo, mo >= 0.26 ? "STRONG" : mo > 0.0 ? "mid" : "weak");
            }
            emit(c.dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, fill, "wick_flag_" + std::to_string(c.tf) + "m");
            return true;
        }
    }

    // ── flag_take (see TrendConfig::ft_tf) — mirrors bot/frontend/src/lib/flags.ts detect() + research flag_take_opt.cpp ──
    static constexpr int kFtOpen = 9 * 60 + 30;
    void ft_reset() {
        ft_m1_.clear(); ft_bars_.clear(); ft_pv_ = ft_vv_ = 0; ft_pv2_ = 0; ft_vw_hist_.clear(); ft_hi_ = -1e18; ft_lo_ = 1e18; ft_or_h_ = -1e18; ft_or_l_ = 1e18; ft_lod_ = 1e18; ft_lod_bar_ = 0;
        ft_reg_.clear(); ft_follow_ = ft_armed_ = false; target_px_ = 0.0;
    }
    void ft_on_m1(const Bar& b) {
        const int mm = b.mod - kFtOpen;                              // minutes after 09:30
        if (mm < 0 || b.mod >= 16 * 60) return;
        const int tf = std::max(1, tc_.ft_tf);
        if (!ft_m1_.empty() && mm <= ft_m1_.back().m0) ft_reset();   // a new day's 09:30 (a late previous-day bar must never seed it)
        ft_m1_.push_back({b.o, b.h, b.l, b.c, b.v, mm, b.bv});
        { const double tp = (b.h + b.l + b.c) / 3.0; ft_pv_ += tp * b.v; ft_pv2_ += tp * tp * b.v; }
        ft_vv_ += b.v; ft_hi_ = std::max(ft_hi_, b.h); ft_lo_ = std::min(ft_lo_, b.l);
        ft_vw_hist_.push_back(ft_vv_ > 0 ? ft_pv_ / ft_vv_ : b.c); while (ft_vw_hist_.size() > 31) ft_vw_hist_.pop_front();   // VWAP per minute, 30 back
        if (mm < 30) { ft_or_h_ = std::max(ft_or_h_, b.h); ft_or_l_ = std::min(ft_or_l_, b.l); }
        if (ft_bars_.empty() || ft_bars_.back().m0 / tf != mm / tf) ft_bars_.push_back({b.o, b.h, b.l, b.c, b.v, mm / tf * tf, b.bv});
        else { FtBar& z = ft_bars_.back(); z.h = std::max(z.h, b.h); z.l = std::min(z.l, b.l); z.c = b.c; z.v += b.v; z.bv += b.bv; }
        const bool chartClose = mm % tf == tf - 1;
        const bool followedBefore = ft_follow_;
        // the flag being followed: the 2m trigger (research loop) and the chart-close bookkeeping
        if (ft_follow_ && b.h > ft_H_) { ft_follow_ = false; ft_armed_ = false; }   // broke out this minute (an armed flag entered on the tick)
        else if (ft_follow_) {
            ft_b2h_ = std::max(ft_b2h_, b.h); ft_hbl_ = std::min(ft_hbl_, b.l);
            if (ft_armed_ && mm >= 330) ft_armed_ = false;            // no 2m trigger after 15:00 (research)
            if (mm % 2 == 1) {                                        // a 2m bar closed
                if (ft_armed_ && ft_p2_ok_ && ft_b2h_ <= ft_H_) {
                    if (ft_b2h_ < ft_p2h_) ft_lh_ = true;
                    const double fln = std::min(ft_flo_, ft_hbl_);
                    if (ft_lh_ && b.c > ft_p2h_ && b.c - fln > 0.5) ft_enter(b.c, fln - 0.25, "flag_take_2m");
                }
                ft_p2h_ = ft_b2h_; ft_p2_ok_ = true; ft_b2h_ = -1e18;
            }
            if (chartClose) {
                ++ft_nb_; ft_flo_ = std::min(ft_flo_, ft_hbl_); ft_hbl_ = 1e18;
                if (b.c < ft_H_ - 0.5 * ft_M_ || ft_nb_ >= 12) { ft_follow_ = false; ft_armed_ = false; }
            }
        }
        if (!chartClose) return;
        // registration at the chart bar's close (the page's detect(): q = the bar that just closed)
        const int q = (int)ft_bars_.size() - 1;
        if (ft_bars_[q].l < ft_lod_) { ft_lod_ = ft_bars_[q].l; ft_lod_bar_ = q; }
        if (q < 6 || followedBefore) return;
        const int minute = ft_bars_[q].m0 + tf; if (minute < 15 || minute >= 270) return;   // 09:45-14:00
        const int h = q - 2; const double H = ft_bars_[h].h;
        if (ft_bars_[h + 1].h > H || ft_bars_[q].h > H) return;
        int l = -1; double L = 1e18; for (int r = std::max(0, h - 15); r <= h - 2; ++r) if (ft_bars_[r].l < L) { L = ft_bars_[r].l; l = r; }
        if (l < 0) return;
        for (int r = l; r <= h; ++r) if (ft_bars_[r].l < L) return;
        double ar = 0; for (int r = 0; r <= q; ++r) ar += ft_bars_[r].h - ft_bars_[r].l; ar /= q + 1;
        const double M = H - L; if (M < 4 * ar) return;
        const double fl0 = std::min(ft_bars_[h + 1].l, ft_bars_[q].l), pull = (H - fl0) / M; if (pull < 0.15 || pull > 0.5) return;
        const double so = ft_m1_.front().o, vw = ft_vv_ > 0 ? ft_pv_ / ft_vv_ : b.c;
        if (!(b.c > so && b.c > vw && ft_hi_ > ft_lo_ && (b.c - so) / (ft_hi_ - ft_lo_) >= 0.55)) return;
        int pb = 1; for (int rq : ft_reg_) if (rq > ft_lod_bar_) ++pb; ft_reg_.push_back(q);
        // follow it (busy) whatever its features — the page and the research do
        ft_follow_ = true; ft_H_ = H; ft_M_ = M; ft_flo_ = fl0; ft_hbl_ = 1e18; ft_nb_ = 0; ft_p2_ok_ = false; ft_b2h_ = -1e18; ft_lh_ = false;
        bool broke = std::floor(H / 100.0) * 100.0 > L;
        auto lvl = [&](double x) { if (x > L && x <= H) broke = true; };
        if (have_prev_) { lvl(prev_hi_); lvl(prev_lo_); }
        if (on_hi_ > on_lo_) { lvl(on_hi_); lvl(on_lo_); }
        if (minute >= 30 && ft_or_h_ > ft_or_l_) { lvl(ft_or_h_); lvl(ft_or_l_); }
        const bool gapUp = have_prev_ && day_atr_ > 0 && (so - prev_close_) / day_atr_ > 0.1;
        const bool take = pb == 1 && broke && gapUp && M >= 5 * ar;
        // the 2026-10-22 tilts: pole size vs the day's ATR, and the aggressor-buy share of the flag bars (no aggressor data → share 0 → passes)
        double fv = 0, fbv = 0; for (int r = h + 1; r <= q; ++r) { fv += ft_bars_[r].v; fbv += ft_bars_[r].bv; }
        const double flow = fv > 0 ? fbv / fv : 0.0;
        const bool poleOk = !(tc_.ft_min_pole_atr > 0) || (day_atr_ > 0 && M >= tc_.ft_min_pole_atr * day_atr_);
        const bool flowOk = !(tc_.ft_flow_max > 0) || flow <= tc_.ft_flow_max;
        const bool slopeOk = !(tc_.ft_vwap_slope_sd > 0) || ft_vwap_slope_ok();
        const bool armed = (take || !tc_.ft_take) && poleOk && flowOk && slopeOk && !sess_.in_position;
        LOG("[TREND flag_take] %s %dm flag registered %02d:%02d · pole %.2f→%.2f (%.1f pts, %.1f× bar, %.2f ATR) · pullback #%d · broke %d · gap %+.2f ATR · flag buy share %.2f → %s",
            ft_stamp().c_str(), tf, (kFtOpen + minute) / 60, (kFtOpen + minute) % 60, L, H, M, M / ar, day_atr_ > 0 ? M / day_atr_ : 0.0, pb, (int)broke, day_atr_ > 0 && have_prev_ ? (so - prev_close_) / day_atr_ : 0.0, flow,
            armed ? (take ? "TAKE — armed" : "armed") : !poleOk ? "pole too small — not armed" : !flowOk ? "buyers already in the flag — not armed" : !slopeOk ? "VWAP not rising — not armed" : tc_.ft_take ? "not TAKE" : "in a position — not armed");
        ft_armed_ = armed;
    }
    // ft_vwap_slope_sd: RTH VWAP now − 30 minutes ago ≥ k × the VWAP standard deviation (needs 31 minutes of session)
    bool ft_vwap_slope_ok() const {
        if (ft_vw_hist_.size() < 31 || ft_vv_ <= 0) return false;
        const double vw = ft_pv_ / ft_vv_, var = ft_pv2_ / ft_vv_ - vw * vw, sd = var > 0 ? std::sqrt(var) : 0.0;
        return sd > 0 && vw - ft_vw_hist_.front() >= tc_.ft_vwap_slope_sd * sd;
    }
    // pole-top break = a buy-stop one tick above the pole top: the first tick through it enters
    // ET "YYYY-MM-DD HH:MM" of the last tick (log lines of flag_take, so a replay can be matched to the research trade by trade)
    std::string ft_stamp() const {
        time_t tt = (time_t)(last_ts_ / 1'000'000LL); struct tm g; gmtime_r(&tt, &g);
        time_t et = tt - (time_t)us_et_offset(g) * 3600; struct tm e; gmtime_r(&et, &e);
        char buf[32]; std::snprintf(buf, sizeof buf, "%04d-%02d-%02d %02d:%02d", e.tm_year + 1900, e.tm_mon + 1, e.tm_mday, e.tm_hour, e.tm_min);
        return buf;
    }
    void ft_on_tick(const OrbTick& t, int mod) {
        if (!ft_armed_ || !ft_follow_ || t.price <= ft_H_) return;
        if (mod - kFtOpen >= 330) { ft_armed_ = false; return; }
        ft_enter(ft_H_ + 0.25, std::min({ft_flo_, ft_hbl_, m1_.l}) - 0.25, "flag_take_pole_top");
    }
    void ft_enter(double px, double stop, const char* why) {
        ft_armed_ = false;
        if (!(px - stop > 0.25)) return;
        int eh, em; to_et(last_ts_, eh, em);
        if (!can_enter(eh * 100 + em, +1)) return;
        stop_dist_ = px - stop; stop_hint_ = stop; target_px_ = ft_H_ + ft_M_;
        LOG("[TREND flag_take] %s ENTRY %s @%.2f stop %.2f (%.2f pts) target %.2f (pole top %.2f + pole %.2f)", ft_stamp().c_str(), why, px, stop, px - stop, target_px_, ft_H_, ft_M_);
        emit(OrbSignal::BUY, px, why);
    }

    // 1-minute bar completed
    void on_m1_close(const Bar& b, int h, int m) {
        const int hhmm = h * 100 + m;
        m1_hist_.push_back(b); if (m1_hist_.size() > 600) m1_hist_.pop_front();
        if (tc_.mode == "gap_or_retest") gr_trail_m1(b);   // before this minute's 5m close can open a trade: the signal bar is not a trail bar
        if (tc_.mode == "noise_momentum" && in_rth_ && rth_open_ > 0.0) {   // |close / 09:30 open − 1| per session minute
            const int mi = b.mod - rth_open_mod_;
            if (mi >= 0 && mi < kNmMinutes) { if ((int)nm_today_.size() != kNmMinutes) nm_today_.assign(kNmMinutes, -1.0); nm_today_[mi] = std::fabs(b.c / rth_open_ - 1.0); ++nm_today_n_; }
        }
        if (in_rth_ && b.v > 0 && b.h >= b.l) {                     // volume profile of the session in progress
            const int lo = (int)std::floor(b.l), hi = (int)std::floor(b.h);
            const double per = b.v / (double)(hi - lo + 1);
            for (int px = lo; px <= hi; ++px) vp_cur_[px] += per;
        }
        // time stop / flip exits evaluated every minute
        if (sess_.in_position && tc_.time_stop_min > 0 && entry_ts_ > 0 &&
            (b.ts - entry_ts_) >= (int64_t)tc_.time_stop_min * 60'000'000LL)
            emit(OrbSignal::FLATTEN_EOD, b.c, "time_stop");
        if (tc_.mode == "range_break") {                    // build the clock-window range from 1m bars
            const int bh = (b.mod / 60) * 100 + b.mod % 60;
            if (in_hhmm(bh, tc_.rb_from, tc_.rb_to)) { rb_hi_ = std::max(rb_hi_, b.h); rb_lo_ = std::min(rb_lo_, b.l); rb_built_ = true; rb_v_ += b.v; rb_bv_ += b.bv; }
            const int nm = (b.mod + 1) % 1440, nh = (nm / 60) * 100 + nm % 60;   // rb_to is EXCLUSIVE (in_hhmm): the last range minute is rb_to − 1
            if (tc_.rb_touch && rb_built_ && !rb_done_ && in_hhmm(bh, tc_.rb_from, tc_.rb_to) && !in_hhmm(nh, tc_.rb_from, tc_.rb_to)) {   // rb_touch: armed the moment the last range minute closes
                rb_done_ = true;
                LOG("[TREND range_break] range %04d-%04d complete: %.2f-%.2f — break orders at %.2f / %.2f", tc_.rb_from, tc_.rb_to, rb_lo_, rb_hi_, rb_hi_ + 0.25, rb_lo_ - 0.25);
            }
            else if (!in_hhmm(bh, tc_.rb_from, tc_.rb_to) && rb_built_ && !rb_done_) {
                rb_done_ = true;
                LOG("[TREND range_break] range %04d-%04d complete: %.2f-%.2f net aggressor %+.3f", tc_.rb_from, tc_.rb_to, rb_lo_, rb_hi_, rb_of());
            }
        }
        // tf aggregation — a tf bar closes as soon as its LAST minute completes
        // (a 09:30–09:34 five-minute bar closes on the first 09:35 tick).
        const int key = b.mod / tc_.tf_min;
        if (tf_cur_.mod < 0 || tf_cur_.mod / tc_.tf_min != key) {
            if (tf_cur_.mod >= 0) on_tf_close(tf_cur_, hhmm);   // safety: a gap skipped the last minute
            tf_cur_ = b; tf_cur_.mod = key * tc_.tf_min;
        } else {
            tf_cur_.h = std::max(tf_cur_.h, b.h); tf_cur_.l = std::min(tf_cur_.l, b.l); tf_cur_.c = b.c; tf_cur_.v += b.v; tf_cur_.bv += b.bv;
        }
        if ((b.mod + 1) / tc_.tf_min != key) {                  // last minute of the bucket
            on_tf_close(tf_cur_, hhmm);
            tf_cur_.mod = -1;
        }
        if (in_rth_) {
            vwap_hist_.push_back(vwap());
            delta_hist_.push_back(cum_delta_); if (delta_hist_.size() > 600) delta_hist_.pop_front();
            const double vw = vwap();
            if (vw > 0) { ++vwap_side_n_; if ((b.c > vw && td_dir_ >= 0) || (b.c < vw && td_dir_ <= 0)) ++vwap_side_ok_; }
        }
        // higher-timeframe EMA for the alignment gate (closes sampled at htf bucket ends)
        if (tc_.htf_tf_min > 0 && (b.mod + 1) % tc_.htf_tf_min == 0) {
            htf_close_ = b.c; ++htf_n_;
            htf_ema_ = htf_ema_ <= 0 ? b.c : htf_ema_ + (2.0 / (tc_.htf_ema + 1)) * (b.c - htf_ema_);
        }
        if (tc_.mode == "trend_day") recognise_trend_day(b, hhmm);
        // minute-driven modes
        if (tc_.mode == "gap_go") mode_gap(b, hhmm);
        else if (tc_.mode == "flag_take") ft_on_m1(b);
        else if (tc_.mode == "wick_flag") { wf_trail_m1(b); if (tc_.wf_confirm) wf_confirm_m1(b); wf_on_m1(b); }
        else if (tc_.mode == "tod_momentum") mode_tod(b, hhmm);
        else if (tc_.mode == "vwap_level") mode_vwap_level(b, hhmm);
        else if (tc_.mode == "rs_continuation") mode_rs(b, hhmm);
    }

    // tf-minute bar completed: indicators then the bar-close modes
    void on_tf_close(const Bar& b, int hhmm) {
        tf_.push_back(b); if (tf_.size() > 400) tf_.erase(tf_.begin());
        const size_t n = tf_.size();
        // ATR (Wilder)
        if (n >= 2) {
            const Bar& p = tf_[n - 2];
            double tr = std::max({b.h - b.l, std::fabs(b.h - p.c), std::fabs(b.l - p.c)});
            atr_ = (atr_ <= 0) ? tr : (atr_ * (tc_.atr_len - 1) + tr) / tc_.atr_len;
        }
        // EMAs
        ema_f_ = ema_f_ <= 0 ? b.c : ema_f_ + (2.0 / (tc_.ema_fast + 1)) * (b.c - ema_f_);
        ema_s_prev5_.push_back(ema_s_); if (ema_s_prev5_.size() > 6) ema_s_prev5_.pop_front();
        ema_s_ = ema_s_ <= 0 ? b.c : ema_s_ + (2.0 / (tc_.ema_slow + 1)) * (b.c - ema_s_);
        ema20_ = ema20_ <= 0 ? b.c : ema20_ + (2.0 / 21.0) * (b.c - ema20_);
        ema_rf_ = ema_rf_ <= 0 ? b.c : ema_rf_ + (2.0 / (tc_.ribbon_fast + 1)) * (b.c - ema_rf_);
        ema_rm_ = ema_rm_ <= 0 ? b.c : ema_rm_ + (2.0 / (tc_.ribbon_mid + 1)) * (b.c - ema_rm_);
        ema_rs_ = ema_rs_ <= 0 ? b.c : ema_rs_ + (2.0 / (tc_.ribbon_slow + 1)) * (b.c - ema_rs_);
        vol_hist_.push_back(b.v); if (vol_hist_.size() > 200) vol_hist_.pop_front();
        bar_delta_hist_.push_back(2.0 * b.bv - b.v); if (bar_delta_hist_.size() > 400) bar_delta_hist_.pop_front();
        if (tc_.mode == "absorption_zone") { ++az_bar_idx_; az_cd_tf_.push_back(cum_delta_); while (az_cd_tf_.size() > tf_.size()) az_cd_tf_.pop_front(); }
        if (atr_ <= 0) return;
        // generic chandelier exit (any mode): best price since entry minus k×ATR
        if (sess_.in_position && tc_.chandelier_mult > 0) {
            best_px_ = pos_dir_ > 0 ? std::max(best_px_, b.h) : std::min(best_px_, b.l);
            const double stop = best_px_ - pos_dir_ * tc_.chandelier_mult * atr_;
            if ((pos_dir_ > 0 && b.c < stop) || (pos_dir_ < 0 && b.c > stop)) { emit(OrbSignal::FLATTEN_EOD, b.c, "chandelier"); return; }
        }
        if (tc_.mode == "multi") {             // TrendConfig::multi_* — every listed mode, in priority order, one position at a time
            // a mode may compute a per-trade stop and then not enter — clear it so it cannot leak into another mode's entry
            for (const auto& m : tc_.multi_modes) {
                if (tc_.multi_qty(m) <= 0) continue;
                if (m == "gap_or_retest") {           // 5-minute bars from the 1-minute stream; the mode sees only completed ones
                    Bar b5; if (!multi_agg5(b, b5)) continue;
                    cur_mode_ = m; if (!sess_.in_position) stop_dist_ = 0.0; dispatch_mode(m, b5, hhmm); continue;
                }
                cur_mode_ = m; if (!sess_.in_position) stop_dist_ = 0.0; dispatch_mode(m, b, hhmm);
            }
            cur_mode_.clear();
        } else dispatch_mode(tc_.mode, b, hhmm);
    }
    void dispatch_mode(const std::string& md, const Bar& b, int hhmm) {
        if (md == "donchian")       mode_donchian(b, hhmm);
        else if (md == "trend_day")     mode_trend_day(b, hhmm);
        else if (md == "failed_breakout") mode_failed_breakout(b, hhmm);
        else if (md == "keltner_ride")  mode_keltner(b, hhmm);
        else if (md == "ichimoku")      mode_ichimoku(b, hhmm);
        else if (md == "roc_momentum")  mode_roc(b, hhmm);
        else if (md == "delta_trend")   mode_delta(b, hhmm);
        else if (md == "fib_pullback")  mode_fib(b, hhmm);
        else if (md == "vwap_fade")     mode_vwap_fade(b, hhmm);
        else if (md == "band_fade")     mode_band_fade(b, hhmm);
        else if (md == "rsi2_pullback") mode_rsi2(b, hhmm);
        else if (md == "ema_pullback") mode_ema_pullback(b, hhmm);
        else if (md == "vwap_trend")   mode_vwap(b, hhmm);
        else if (md == "opening_drive") mode_drive(b, hhmm);
        else if (md == "asia_sweep")   mode_asia_sweep(b, hhmm);
        else if (md == "round_break")  mode_round_break(b, hhmm);
        else if (md == "gap_or_retest") mode_gap_or_retest(b, hhmm);
        else if (md == "sess_cont")     mode_sess_cont(b, hhmm);
        else if (md == "box_go")       mode_box_go(b, hhmm);
        else if (md == "mom_dir")      mode_mom_dir(b, hhmm);
        else if (md == "path_dir")     mode_path_dir(b, hhmm);
        else if (md == "flag5")        mode_flag5(b, hhmm);
        else if (md == "gap_breakout") mode_gap_breakout(b, hhmm);
        else if (md == "bdh")          mode_bdh(b, hhmm);
        else if (md == "mom_pullback") mode_mom_pullback(b, hhmm);
        else if (md == "pdhl_breakout") mode_pdhl(b, hhmm);
        else if (md == "squeeze")      mode_squeeze(b, hhmm);
        else if (md == "supertrend")   mode_supertrend(b, hhmm);
        else if (md == "nr7")          mode_nr7(b, hhmm);
        else if (md == "ema_ribbon")   mode_ema_ribbon(b, hhmm);
        else if (md == "thrust_fade")  mode_thrust_fade(b, hhmm);
        else if (md == "absorption_reversal") mode_absorption(b, hhmm);
        else if (md == "delta_divergence")    mode_delta_div(b, hhmm);
        else if (md == "volume_burst")        mode_volume_burst(b, hhmm);
        else if (md == "orb_retest")          mode_orb_retest(b, hhmm);
        else if (md == "gap_fade")            mode_gap_fade(b, hhmm);
        else if (md == "news_break")          mode_news_break(b, hhmm);
        else if (md == "ib_break")            mode_ib_break(b, hhmm);
        else if (md == "hold")                mode_hold(b, hhmm);
        else if (md == "atr_break")           mode_atr_break(b, hhmm);
        else if (md == "vprofile")            mode_vprofile(b, hhmm);
        else if (md == "level_fade")          mode_level_fade(b, hhmm);
        else if (md == "vwap_reclaim")        mode_vwap_reclaim(b, hhmm);
        else if (md == "open_scalp")          mode_open_scalp(b, hhmm);
        else if (md == "range_break")         mode_range_break(b, hhmm);
        else if (md == "noise_momentum")      mode_noise(b, hhmm);
        else if (md == "absorption_zone")     mode_az(b, hhmm);
        else if (md == "trend_confirm")       mode_tcf(b, hhmm);
        else if (md == "vwap_wave")           mode_vwap_wave(b, hhmm);
    }

    // ── modes ────────────────────────────────────────────────────────────────
    void mode_donchian(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); const int N = tc_.donchian_n;
        if ((int)n < N + 1) return;
        double hh = std::numeric_limits<double>::lowest(), ll = std::numeric_limits<double>::max();
        for (size_t i = n - 1 - N; i < n - 1; ++i) { hh = std::max(hh, tf_[i].h); ll = std::min(ll, tf_[i].l); }
        if (b.c > hh && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "donchian_high_" + std::to_string(N));
        else if (b.c < ll && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "donchian_low_" + std::to_string(N));
    }
    void mode_ema_pullback(const Bar& b, int hhmm) {
        const size_t n = tf_.size();
        if ((int)n < tc_.ema_slow + 6 || ema_s_prev5_.size() < 6) return;
        const bool up = ema_f_ > ema_s_ && ema_s_ > ema_s_prev5_.front();
        const bool dn = ema_f_ < ema_s_ && ema_s_ < ema_s_prev5_.front();
        // flip exit
        if (sess_.in_position && tc_.exit_on_flip && ((pos_dir_ > 0 && ema_f_ < ema_s_) || (pos_dir_ < 0 && ema_f_ > ema_s_))) {
            emit(OrbSignal::FLATTEN_EOD, b.c, "ema_flip"); return;
        }
        const double tol = tc_.pullback_tol_atr * atr_;
        // a bar within the last K (excluding this one) that touched the fast EMA
        bool touched = false; double trig_hi = 0, trig_lo = 0;
        for (int k = 2; k <= tc_.pullback_lookback + 1 && (int)n - k >= 0; ++k) {
            const Bar& x = tf_[n - k];
            if (up && x.l <= ema_f_ + tol) { touched = true; trig_hi = std::max(trig_hi, x.h); }
            if (dn && x.h >= ema_f_ - tol) { touched = true; trig_lo = (trig_lo == 0) ? x.l : std::min(trig_lo, x.l); }
        }
        if (!touched) return;
        if (up && b.c > trig_hi && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "ema_pullback_long");
        else if (dn && trig_lo > 0 && b.c < trig_lo && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "ema_pullback_short");
    }
    void mode_vwap(const Bar& b, int hhmm) {
        if (!in_rth_ || vwap_v_ <= 0 || (int)vwap_hist_.size() < tc_.vwap_slope_bars * tc_.tf_min + 1) return;
        const double vw = vwap(); const double vw_prev = vwap_hist_[vwap_hist_.size() - 1 - tc_.vwap_slope_bars * tc_.tf_min];
        const double tol = tc_.vwap_tol_atr * atr_;
        const bool rising = vw > vw_prev, falling = vw < vw_prev;
        if (rising && b.l <= vw + tol && b.c > vw && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "vwap_hold_long");
        else if (falling && b.h >= vw - tol && b.c < vw && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "vwap_hold_short");
    }
    // ── vwap_level (see TrendConfig::vl_cells) — mirrors research/programs/ny_e2e.cpp line for line ──────────────────
    struct VlCell { bool g1 = false, ew = false, eb = false, el = false, ec = false; };
    struct VlPending { int dir; double trig, ext, L, sd; int until; int lv; };   // EB: a wick waiting for its break
    void vl_parse_cells() {
        vl_cells_.clear();
        std::string s = tc_.vl_cells;
        for (size_t p = 0; p < s.size();) {
            size_t e = s.find(';', p); if (e == std::string::npos) e = s.size();
            const std::string cell = s.substr(p, e - p); p = e + 1;
            const size_t a = cell.find(':'), b = cell.find(':', a == std::string::npos ? cell.size() : a + 1);
            if (a == std::string::npos || b == std::string::npos) continue;
            const int hhmm = std::atoi(cell.substr(0, a).c_str()); VlCell c;
            c.g1 = cell.substr(a + 1, b - a - 1) == "G1";
            const std::string en = cell.substr(b + 1);
            c.ew = en.find("EW") != std::string::npos; c.eb = en.find("EB") != std::string::npos;
            c.el = en.find("EL") != std::string::npos; c.ec = en.find("EC") != std::string::npos;
            vl_cells_[(hhmm / 100) * 60 + hhmm % 100] = c;
        }
    }
    void vl_reset() {
        vl_e7_ = vl_e9_ = vl_e7p_ = vl_e9p_ = 0.0; vl_ema_init_ = false; vl_prev_c_ = vl_prev_vw_ = vl_prev_sd_ = 0.0; vl_idx_ = 0;
        vl_last_at_[0] = vl_last_at_[1] = vl_last_at_[2] = 0; vl_pgap_ = 0; vl_path_done_ = false;
        vl_or_hi_ = std::numeric_limits<double>::lowest(); vl_or_lo_ = std::numeric_limits<double>::max(); vl_pend_.clear();
    }
    static int vl_slot(int mod) { return mod < 600 ? 575 : mod < 630 ? 600 : mod < 660 ? 630 : mod < 720 ? 660 : 720; }
    void vl_fire(int dir, double px, double stop, int lv, const char* how) {
        stop_dist_ = stop;
        LOG("[TREND vwap_level] %s %s @%.2f at %s (vwap %.2f sd %.2f) stop %.2f pts", dir > 0 ? "LONG" : "SHORT", how, px,
            lv == 0 ? "VWAP" : lv > 0 ? "+1SD" : "-1SD", vwap(), vwap_sd(), stop);
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, px, std::string("vwap_level_") + how + (dir > 0 ? "_long" : "_short"));
    }
    void mode_vwap_level(const Bar& b, int hhmm) {
        if (!in_rth_ || vwap_v_ <= 0 || b.mod < 9 * 60 + 30 || b.ts < rth_open_ts_) return;   // a bar that began before this session
        const int m = b.mod; ++vl_idx_;
        if (!vl_ema_init_) { vl_e7_ = vl_e9_ = vl_e7p_ = vl_e9p_ = b.c; vl_ema_init_ = true; }
        else {
            vl_e7p_ = vl_e7_; vl_e9p_ = vl_e9_;
            vl_e7_ += (b.c - vl_e7_) * (2.0 / (tc_.vl_ema_fast + 1)); vl_e9_ += (b.c - vl_e9_) * (2.0 / (tc_.vl_ema_slow + 1));
        }
        // the 10:00 path on the gap side (G1), decided once at the close of the bar stamped 10:00 — bars 09:30 .. 10:00 inclusive
        if (m <= 600) {
            vl_or_hi_ = std::max(vl_or_hi_, b.h); vl_or_lo_ = std::min(vl_or_lo_, b.l);
            if (m == 600 && !vl_path_done_) {
                vl_path_done_ = true;
                const double mv = b.c - rth_open_, path = std::fabs(mv) / std::max(vl_or_hi_ - vl_or_lo_, 1.0);
                if (path >= tc_.vl_path_min && have_prev_ && day_atr_ > 0.0) {
                    const double g = (rth_open_ - prev_close_) / day_atr_; const int md = mv > 0 ? 1 : -1;
                    if (std::fabs(g) >= tc_.vl_gap_min_atr && (g > 0 ? 1 : -1) == md) vl_pgap_ = md;
                }
                LOG("[TREND vwap_level] 10:00 path %.2f (close %.2f vs open %.2f on a %.2f range), gap %+.2f → G1 side %s", path, b.c, rth_open_,
                    vl_or_hi_ - vl_or_lo_, have_prev_ ? rth_open_ - prev_close_ : 0.0, vl_pgap_ > 0 ? "up" : vl_pgap_ < 0 ? "down" : "none");
            }
        }
        const double vw = vwap(), sd = vwap_sd(); const int since = m - (9 * 60 + 30); const size_t nh = vwap_hist_.size();
        const double prev_c = vl_prev_c_, prev_vw = vl_prev_vw_, prev_sd = vl_prev_sd_;
        vl_prev_c_ = b.c; vl_prev_vw_ = vw; vl_prev_sd_ = sd;
        if (since < 5 || !(sd > 0.0) || nh < 2) return;
        for (int lv = -1; lv <= 1; ++lv) {                                   // level touches this bar (EL memory)
            const double L = vw + lv * sd;
            if (b.l <= L + 0.1 * sd && b.h >= L - 0.1 * sd) vl_last_at_[lv + 1] = vl_idx_;
        }
        const int lb = std::min(30, since); if (nh <= (size_t)lb) return;
        const double slope = (vw - vwap_hist_[nh - 1 - lb]) / sd;
        const int dir = slope > tc_.vl_slope_sd ? 1 : slope < -tc_.vl_slope_sd ? -1 : 0;
        if (dir == 0 || m >= 15 * 60 + 40) return;
        const auto it = vl_cells_.find(vl_slot(m)); if (it == vl_cells_.end()) return;
        const VlCell& cell = it->second;
        if (cell.g1 && !(m > 600 && vl_pgap_ == dir)) return;
        const double rg = b.h - b.l;
        for (int lv = -1; lv <= 1; ++lv) {
            if (dir * lv < 0) continue;
            const double L = vw + lv * sd;
            const bool wick = rg > 0 && (dir > 0 ? (b.l <= L && b.c > L && std::min(b.o, b.c) - b.l >= 0.5 * rg)
                                                  : (b.h >= L && b.c < L && b.h - std::max(b.o, b.c) >= 0.5 * rg));
            if (wick) {
                const double stop = std::max(tc_.vl_stop_min, dir * (b.c - (L - dir * tc_.vl_stop_sd * sd)));
                if (cell.ew && can_enter(hhmm, dir)) { vl_fire(dir, b.c, stop, lv, "wick"); return; }
                if (cell.eb) vl_pend_.push_back({dir, dir > 0 ? b.h + tc_.vl_tick : b.l - tc_.vl_tick, dir > 0 ? b.l : b.h, L, sd, vl_idx_ + 2, lv});
            }
            const int la = vl_last_at_[lv + 1];
            if (cell.el && la && la != vl_idx_ && vl_idx_ - la <= 10 && prev_sd > 0.0
                && dir * (b.c - (L + dir * tc_.vl_leave_sd * sd)) >= 0.0
                && dir * (prev_c - (prev_vw + lv * prev_sd + dir * tc_.vl_leave_sd * prev_sd)) < 0.0
                && dir * (vl_e7_ - vl_e9_) > 0.0) {
                const double stop = std::max(tc_.vl_stop_min, dir * (b.c - (L - dir * tc_.vl_stop_sd * sd)));
                if (can_enter(hhmm, dir)) { vl_fire(dir, b.c, stop, lv, "leave"); return; }
            }
        }
        if (cell.ec && vl_idx_ >= 2 && dir * (vl_e7_ - vl_e9_) > 0.0 && dir * (vl_e7p_ - vl_e9p_) <= 0.0 && dir * (b.c - vw) > 0.0 && day_atr_ > 0.0) {
            const double stop = std::max(tc_.vl_stop_min, tc_.vl_ec_stop_atr * day_atr_ * tc_.vl_stop_sd / 0.5);
            if (can_enter(hhmm, dir)) vl_fire(dir, b.c, stop, 0, "ema_cross");
        }
    }
    // EB: the stop order past the wick bar, filled on the tick that crosses it; cancelled when the wick's extreme gives way or
    // after 3 bars (until = the wick bar's index + 2: the bars idx+1 .. idx+3 are the ones whose ticks arrive while vl_idx_ ≤ until)
    void vl_on_tick(const OrbTick& t) {
        for (auto it = vl_pend_.begin(); it != vl_pend_.end();) {
            const VlPending p = *it;
            if (vl_idx_ > p.until || (p.dir > 0 ? t.price <= p.ext - tc_.vl_tick : t.price >= p.ext + tc_.vl_tick)) { it = vl_pend_.erase(it); continue; }
            if (p.dir > 0 ? t.price >= p.trig : t.price <= p.trig) {
                int h, mm; to_et(t.ts_micros, h, mm);
                const double stop = std::max(tc_.vl_stop_min, p.dir * (t.price - (p.L - p.dir * tc_.vl_stop_sd * p.sd)));
                it = vl_pend_.erase(it);
                if (can_enter(h * 100 + mm, p.dir)) { vl_pend_.clear(); vl_fire(p.dir, t.price, stop, p.lv, "wick_break"); return; }
                continue;
            }
            ++it;
        }
    }
    void mode_drive(const Bar& b, int hhmm) {
        if (!in_rth_) return;
        if (sess_.in_position && pos_dir_ != 0 && drive_exit_check(b)) return;
        const int mod = (hhmm / 100) * 60 + hhmm % 100;
        if (!drive_done_ && mod >= rth_open_mod_ + tc_.drive_minutes) {
            drive_done_ = true;
            const double mv = b.c - rth_open_;
            const double a = tc_.drive_day_atr ? day_atr_ : atr_;          // no day ATR → no drive (fail closed)
            drive_dir_ = (a > 0.0 && std::fabs(mv) >= tc_.drive_min_atr * a) ? (mv > 0 ? 1 : -1) : 0;
            LOG("[TREND opening_drive] drive after %dm = %+.2f (atr %.2f) → dir %d", tc_.drive_minutes, mv, a, drive_dir_);
            // Late re-checks run only on days the main move was too small (before any score filter); no ATR → none.
            late_armed_ = tc_.drive_late_count > 0 && a > 0.0 && drive_dir_ == 0;
            if (tc_.drive_late_only) drive_dir_ = 0;                       // main decision is the skip test only
            last_units_ = 0; stop_dist_ = 0.0;
            if (drive_dir_ != 0 && tc_.drive_score_min > 0) {
                const int sc = drive_score(drive_dir_, mv, a);
                if (sc < tc_.drive_score_min) {
                    LOG("[TREND opening_drive] score %d < %d — no trade today", sc, tc_.drive_score_min);
                    drive_dir_ = 0;
                } else if (tc_.drive_score_units) last_units_ = sc - 1;
            }
            if (drive_dir_ != 0 && !drive_context_ok(drive_dir_)) {
                LOG("[TREND opening_drive] context condition fails for dir %d — no main entry, late checks armed", drive_dir_);
                drive_dir_ = 0;
                late_armed_ = tc_.drive_late_count > 0 && a > 0.0;
            }
            if (drive_dir_ != 0 && tc_.drive_stop_atr > 0.0) stop_dist_ = tc_.drive_stop_atr * a;
            if (tc_.drive_market && drive_dir_ != 0 && hhmm >= tc_.drive_entry_from && hhmm < tc_.drive_entry_to
                && can_enter(hhmm, drive_dir_)) {
                drive_arm_exit(b);
                emit(drive_dir_ > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, drive_dir_ > 0 ? "drive_market_long" : "drive_market_short");
            }
            return;
        }
        if (late_armed_ && drive_late_i_ < tc_.drive_late_count
            && mod >= rth_open_mod_ + tc_.drive_late_minutes + drive_late_i_ * tc_.drive_late_step) {
            ++drive_late_i_;
            const double a = tc_.drive_day_atr ? day_atr_ : atr_;
            const double mv = b.c - rth_open_;
            const double k = (drive_late_i_ == tc_.drive_late_count && tc_.drive_late_last_min_atr >= 0.0)
                                 ? tc_.drive_late_last_min_atr : tc_.drive_late_min_atr;
            LOG("[TREND opening_drive] late check %d at %04d: move %+.2f (atr %.2f, need %.2f)",
                drive_late_i_, hhmm, mv, a, k * a);
            if (a > 0.0 && mv != 0.0 && std::fabs(mv) >= k * a) {
                const int d = mv > 0 ? 1 : -1;
                if (!drive_context_ok(d)) {                               // stays armed: every check carries the condition
                    LOG("[TREND opening_drive] late check %d: context condition fails for dir %d", drive_late_i_, d);
                    return;
                }
                late_armed_ = false;                                      // one late trade per day
                last_units_ = 0;
                stop_dist_ = tc_.drive_stop_atr > 0.0 ? tc_.drive_stop_atr * a : 0.0;
                if (can_enter(hhmm, d)) {
                    drive_arm_exit(b);
                    emit(d > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, d > 0 ? "drive_late_long" : "drive_late_short");
                }
            }
            return;
        }
        if (tc_.drive_market) return;                                     // market variant: one decision, no pullback entries
        if (drive_dir_ == 0 || hhmm < tc_.drive_entry_from || hhmm >= tc_.drive_entry_to) return;
        const size_t n = tf_.size(); if (n < 3) return;
        const Bar& p = tf_[n - 2];
        // pullback bar (against the drive) followed by a bar closing back with the drive
        if (drive_dir_ > 0 && p.c < p.o && b.c > p.h && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "drive_pullback_long");
        else if (drive_dir_ < 0 && p.c > p.o && b.c < p.l && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "drive_pullback_short");
    }
    // TrendConfig::lf_* — Asia-range sweep with trapped aggressors (fade).
    void mode_asia_sweep(const Bar& b, int hhmm) {
        if (b.v > 0 && b.bv > 0) lf_flow_seen_ = true;
        const bool asia = b.mod >= 20 * 60 || b.mod < 3 * 60;              // bar starts inside 20:00–03:00
        if (asia) {
            lf_hi_ = lf_n_ ? std::max(lf_hi_, b.h) : b.h; lf_lo_ = lf_n_ ? std::min(lf_lo_, b.l) : b.l; ++lf_n_;
            return;
        }
        if (b.mod < 3 * 60 || b.mod > 11 * 60 + 25 || lf_n_ == 0 || !lf_flow_seen_ || b.v <= 0 || day_atr_ <= 0.0) return;
        const double d = 2.0 * b.bv - b.v, a = tc_.lf_delta_min * b.v;
        int dir = 0;
        if (b.h > lf_hi_ && b.c < lf_hi_ && d >= a) dir = -1;               // buyers trapped above the Asia high
        else if (b.l < lf_lo_ && b.c > lf_lo_ && d <= -a) dir = +1;         // sellers trapped below the Asia low
        if (dir == 0 || !can_enter(hhmm, dir)) return;
        stop_dist_ = tc_.lf_stop_atr * day_atr_;
        LOG("[TREND asia_sweep] Asia %.2f-%.2f, bar %.2f-%.2f close %.2f delta %+.0f/%.0f → %s", lf_lo_, lf_hi_, b.l, b.h, b.c, d, b.v, dir > 0 ? "LONG" : "SHORT");
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "asia_sweep_long" : "asia_sweep_short");
    }
    // TrendConfig::lf_* — break of the round_step band around the 09:30 open with order flow (follow).
    void mode_round_break(const Bar& b, int hhmm) {
        if (b.v > 0 && b.bv > 0) lf_flow_seen_ = true;
        const double prev_c = lf_prev_c_; lf_prev_c_ = b.c;
        if (!in_rth_ || rth_open_ <= 0.0 || b.mod < 9 * 60 + 30 || b.mod > 11 * 60 + 55) return;
        if (!lf_flow_seen_ || b.v <= 0 || day_atr_ <= 0.0 || tc_.round_step <= 0.0 || prev_c <= 0.0) return;
        const double lo = std::floor(rth_open_ / tc_.round_step) * tc_.round_step, hi = lo + tc_.round_step;
        const double d = 2.0 * b.bv - b.v, a = tc_.lf_delta_min * b.v;
        int dir = 0;
        if (b.c > hi && prev_c <= hi && d >= a) dir = +1;
        else if (b.c < lo && prev_c >= lo && d <= -a) dir = -1;
        if (dir == 0 || !can_enter(hhmm, dir)) return;
        stop_dist_ = tc_.lf_stop_atr * day_atr_;
        LOG("[TREND round_break] band %.0f-%.0f (open %.2f), close %.2f prev %.2f delta %+.0f/%.0f → %s", lo, hi, rth_open_, b.c, prev_c, d, b.v, dir > 0 ? "LONG" : "SHORT");
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "round_break_long" : "round_break_short");
    }
    void mode_mom_dir(const Bar& b, int hhmm) {
        // every 1-minute close: keep the last mom_window + 1 closes and build 5-minute bars (EMA from 18:00)
        mom_c_.push_back(b.c); while ((int)mom_c_.size() > tc_.mom_window + 1) mom_c_.pop_front();
        mom_hl_.push_back({b.h, b.l}); while (mom_hl_.size() > 35) mom_hl_.pop_front();   // last 35 one-minute highs / lows (dip entry)
        // the plan's direction, tracked on every RTH minute (same rules as scripts/daily_plan_live.jq)
        if (in_rth_ && rth_open_ > 0.0 && day_atr_ > 0.0) {
            if (b.mod >= 9 * 60 + 30 && b.mod < 9 * 60 + 45) { mp_orh_ = mp_orn_ ? std::max(mp_orh_, b.h) : b.h; mp_orl_ = mp_orn_ ? std::min(mp_orl_, b.l) : b.l; ++mp_orn_; }
            const int endm = b.mod + 1;
            if (!mp_dir_ && (endm == 9 * 60 + 50 || endm == 10 * 60 + 30 || endm == 11 * 60 || endm == 11 * 60 + 30)) {
                const double mv = b.c - rth_open_, k = endm == 9 * 60 + 50 ? 0.25 : 0.30;
                if (std::fabs(mv) >= k * day_atr_) mp_dir_ = mv > 0 ? 1 : -1; }
        }
        if (b.mod % 5 == 0 || mom_n5_ == 0) { mom_h5_ = b.h; mom_l5_ = b.l; mom_n5_ = 1; } else { mom_h5_ = std::max(mom_h5_, b.h); mom_l5_ = std::min(mom_l5_, b.l); ++mom_n5_; }
        if (b.mod % 5 != 4) { return; }                            // only at a 5-minute close
        const double prev5 = mom_prev5_; mom_prev5_ = b.c;
        const double vw_before = mom_vwap_prev5_; mom_vwap_prev5_ = vwap();   // VWAP at the previous 5-min close (= before this bar)
        if (!mp_dir_ && !mp_gr_done_ && in_rth_ && have_prev_ && day_atr_ > 0.0 && mp_orn_ >= 15 && b.mod + 1 >= 9 * 60 + 50 && b.mod + 1 <= 13 * 60 + 55) {   // gap retest
            const int g = gap_ >= 0.1 * day_atr_ ? 1 : gap_ <= -0.1 * day_atr_ ? -1 : 0;
            if (!g) mp_gr_done_ = true;
            else if (g > 0 ? (mom_l5_ <= mp_orh_ && b.c > mp_orh_) : (mom_h5_ >= mp_orl_ && b.c < mp_orl_)) { mp_dir_ = g; mp_gr_done_ = true; } }
        const double ema_prev = mom_ema_; const double k = 2.0 / (tc_.mom_ema_len + 1);
        mom_ema_ = mom_ema_ <= 0.0 ? b.c : mom_ema_ + k * (b.c - mom_ema_);
        const int end = b.mod + 1;
        if (!in_rth_ || mom_halt_ || rth_open_ <= 0.0 || day_atr_ <= 0.0 || end < 9 * 60 + 45 || end > (tc_.mom_last_entry / 100) * 60 + tc_.mom_last_entry % 100) return;
        if ((int)mom_c_.size() < tc_.mom_window + 1) return;
        double path = 0.0; for (size_t i = 1; i < mom_c_.size(); ++i) path += std::fabs(mom_c_[i] - mom_c_[i - 1]);
        const double net = mom_c_.back() - mom_c_.front();
        if (path <= 0.0 || std::fabs(net) / path < tc_.mom_eff) return;
        const int dir = net > 0 ? 1 : -1; const double vw = vwap();
        if (tc_.mom_need_plan && mp_dir_ != dir) return;            // the plan's direction must already agree
        if (vw <= 0.0 || dir * (b.c - vw) <= 0.0 || dir * (b.c - rth_open_) <= 0.0) return;
        const std::string entry = !tc_.mom_entry.empty() ? tc_.mom_entry : (tc_.mom_entry_ema ? "ema" : "any");
        if (entry == "ema") {
            if (ema_prev <= 0.0) return;
            const double tol = tc_.mom_ema_tol_atr * day_atr_;
            if (!(dir > 0 ? (mom_l5_ <= ema_prev + tol && b.c > ema_prev) : (mom_h5_ >= ema_prev - tol && b.c < ema_prev))) return;
        } else if (entry == "vwap") {
            const double vw5 = vw_before, tol = tc_.mom_vwap_tol_atr * day_atr_;   // VWAP before this 5-min bar
            if (vw5 <= 0.0 || !(dir > 0 ? (mom_l5_ <= vw5 + tol && b.c > vw5) : (mom_h5_ >= vw5 - tol && b.c < vw5))) return;
        } else if (entry == "dip") {
            if (mom_hl_.size() < 35 || prev5 <= 0.0) return;
            double ex = dir > 0 ? -1e18 : 1e18; for (size_t i = 0; i + 5 < mom_hl_.size(); ++i) ex = dir > 0 ? std::max(ex, mom_hl_[i].first) : std::min(ex, mom_hl_[i].second);
            const double back = dir > 0 ? ex - mom_l5_ : mom_h5_ - ex;
            if (back < tc_.mom_dip_atr * day_atr_ || !(dir > 0 ? b.c > prev5 : b.c < prev5)) return;
        }
        if (!can_enter(hhmm, dir)) return;
        stop_dist_ = tc_.mom_stop_atr * day_atr_;
        LOG("[TREND mom_dir] %d-min move %+.2f (efficiency %.2f), close %.2f vs VWAP %.2f / open %.2f → %s",
            tc_.mom_window, net, std::fabs(net) / path, b.c, vw, rth_open_, dir > 0 ? "LONG" : "SHORT");
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "mom_dir_long" : "mom_dir_short");
    }
    // TrendConfig::f5_* — the 5-minute flag with the day (bar k back = f5_[13 - k], k = 1 the bar that just closed).
    void mode_flag5(const Bar& b, int hhmm) {
        f5_.push_back(b); while (f5_.size() > 13) f5_.pop_front();
        if (f5_.size() < 13 || !in_rth_ || rth_open_ <= 0.0 || day_atr_ <= 0.0) return;
        const int close_mod = b.mod + tc_.tf_min;                       // the scan clock is the bar's close
        if (close_mod < (tc_.f5_from / 100) * 60 + tc_.f5_from % 100 || close_mod > (tc_.f5_to / 100) * 60 + tc_.f5_to % 100) return;
        if (in_roll_window(b.ts)) return;
        const double pole = f5_[6].c - f5_[0].c;
        double fh = std::numeric_limits<double>::lowest(), fl = std::numeric_limits<double>::max();
        for (int i = 7; i <= 11; ++i) { fh = std::max(fh, f5_[i].h); fl = std::min(fl, f5_[i].l); }
        const double vw = vwap(), eff = std::fabs(b.c - rth_open_) / std::max(day_hi_ - day_lo_, 1.0), M = tc_.f5_m * day_atr_;
        if (vw <= 0.0 || eff < tc_.f5_min_eff) return;
        int dir = 0;
        if (pole >= M && fh - fl <= tc_.f5_flag_ratio * pole && b.c > fh && b.c > rth_open_ && b.c > vw) dir = 1;
        else if (pole <= -M && fh - fl <= -tc_.f5_flag_ratio * pole && b.c < fl && b.c < rth_open_ && b.c < vw) dir = -1;
        if (dir == 0 || !can_enter(hhmm, dir)) return;
        stop_dist_ = std::max(b.c - fl, fh - b.c) + 0.25;
        LOG("[TREND flag5] pole %+.2f (%.2f ATR), flag %.2f-%.2f, close %.2f, open %.2f, VWAP %.2f, path %.2f → %s, stop %.2f pts",
            pole, pole / day_atr_, fl, fh, b.c, rth_open_, vw, eff, dir > 0 ? "LONG" : "SHORT", stop_dist_);
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "flag5_long" : "flag5_short");
    }
    void mode_path_dir(const Bar& b, int hhmm) {
        pd_c_.push_back(b.c); while ((int)pd_c_.size() > tc_.pd_mom_window + 1) pd_c_.pop_front();   // every 1-minute close
        if (pd_done_ || !in_rth_ || rth_open_ <= 0.0 || day_atr_ <= 0.0) return;
        if (b.mod + 1 != (tc_.pd_at / 100) * 60 + tc_.pd_at % 100) return;
        pd_done_ = true;                                                // one look a day, at pd_at
        last_units_ = 0;
        if (!path_dir_signal(b, hhmm) && tc_.pd_presence_qty > 0 && tc_.pd_presence_pts > 0.0) {
            const int dir = b.c >= rth_open_ ? 1 : -1;
            if (!can_enter(hhmm, dir)) return;
            stop_dist_ = tc_.pd_presence_pts; last_units_ = tc_.pd_presence_qty; presence_ = true;
            LOG("[TREND path_dir] no path_dir trade — PRESENCE %s %d contract(s), stop/target %.2f pts (close %.2f vs open %.2f)",
                dir > 0 ? "LONG" : "SHORT", tc_.pd_presence_qty, tc_.pd_presence_pts, b.c, rth_open_);
            emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "presence_long" : "presence_short");
        }
    }
    // The path_dir rule at the pd_at close: emits and returns true when it trades, false otherwise.
    bool path_dir_signal(const Bar& b, int hhmm) {
        presence_ = false;
        auto gap_dir = [&]() -> int {
            if (!have_prev_) return 0;
            if (tc_.pd_skip_rollwin && in_roll_window(b.ts)) { LOG("[TREND path_dir] roll window — gap side off today"); return 0; }
            return gap_ >= tc_.pd_gap_min_atr * day_atr_ ? 1 : gap_ <= -tc_.pd_gap_min_atr * day_atr_ ? -1 : 0; };
        auto mom_dir = [&]() -> int {
            if ((int)pd_c_.size() < tc_.pd_mom_window + 1) return 0;
            double path = 0.0; for (size_t i = 1; i < pd_c_.size(); ++i) path += std::fabs(pd_c_[i] - pd_c_[i - 1]);
            const double net = pd_c_.back() - pd_c_.front(), vw = vwap();
            if (path <= 0.0 || std::fabs(net) / path < tc_.pd_mom_eff || vw <= 0.0) return 0;
            const int d = net > 0 ? 1 : -1;
            return d * (b.c - vw) > 0.0 ? d : 0; };
        int dir = 0, sides = 0;
        if (tc_.pd_source == "gap") dir = gap_dir();
        else if (tc_.pd_source == "mom") dir = mom_dir();
        else if (tc_.pd_source == "both") {
            // each side must also have price on its side of the open (the rule below) to count
            const int g = gap_dir(), m = mom_dir();
            const int gs = g != 0 && g * (b.c - rth_open_) > 0.0 ? g : 0, ms = m != 0 && m * (b.c - rth_open_) > 0.0 ? m : 0;
            if (gs && ms && gs != ms) { LOG("[TREND path_dir] both: gap %+d vs momentum %+d disagree — no trade", gs, ms); return false; }
            dir = gs ? gs : ms; sides = (gs != 0) + (ms != 0);
        }
        if (dir == 0 || dir * (b.c - rth_open_) <= 0.0) return false;         // price on the direction's side of the open
        if (tc_.pd_vband_sd > 0.0) {                                    // beyond the VWAP band on the trade's side
            const double vw = vwap(), sd = vwap_sd();
            if (!(vw > 0.0 && sd > 0.0) || dir * (b.c - vw) <= tc_.pd_vband_sd * sd) {
                LOG("[TREND path_dir] %s %s, close %.2f within %.2f SD of VWAP %.2f (SD %.2f) — no trade", tc_.pd_source.c_str(),
                    dir > 0 ? "up" : "down", b.c, tc_.pd_vband_sd, vw, sd);
                return false;
            }
        }
        const double range = std::max(day_hi_ - day_lo_, 1.0), eff = std::fabs(b.c - rth_open_) / range;
        if (eff < tc_.pd_min_eff) { LOG("[TREND path_dir] %s %s, path %.2f < %.2f — no trade", tc_.pd_source.c_str(), dir > 0 ? "up" : "down", eff, tc_.pd_min_eff); return false; }
        if (!can_enter(hhmm, dir)) return false;
        stop_dist_ = tc_.pd_stop_atr * day_atr_;
        if (tc_.pd_source == "both" && tc_.pd_unit_qty > 0) last_units_ = tc_.pd_unit_qty * sides;
        LOG("[TREND path_dir] %s side %s (%d side(s)), gap %+.2f (%.2f ATR), path %.2f, close %.2f vs open %.2f → %s", tc_.pd_source.c_str(),
            dir > 0 ? "up" : "down", sides, gap_, gap_ / day_atr_, eff, b.c, rth_open_, dir > 0 ? "LONG" : "SHORT");
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "path_dir_long" : "path_dir_short");
        return true;
    }
    void mode_box_go(const Bar& b, int hhmm) {
        if (!in_rth_ || b.mod < 9 * 60 + 30) return;
        // bars of this session only: the break bar must start at or after 09:30
        const Bar b3 = bg_hist_[0], b2 = bg_hist_[1];
        const int have = bg_n_;
        bg_hist_[0] = bg_hist_[1]; bg_hist_[1] = b; bg_n_ = std::min(2, bg_n_ + 1);
        if (bg_done_ || have < 2 || b.mod < 9 * 60 + 40 || b.mod > 13 * 60 + 55) return;
        if (!have_prev_ || day_atr_ <= 0.0 || on_hi_ <= on_lo_) return;
        const int dir = gap_ >= tc_.bg_gap_min_atr * day_atr_ ? 1 : gap_ <= -tc_.bg_gap_min_atr * day_atr_ ? -1 : 0;
        if (dir == 0) { bg_done_ = true; return; }                       // no gap side today
        const double H = on_hi_, L = on_lo_, brk = b3.h - b3.l, box = b2.h - b2.l;
        const bool up = b3.c > H && b3.o <= H && b2.l > H && box <= tc_.bg_box_ratio * brk && b.c > b2.h;
        const bool dn = b3.c < L && b3.o >= L && b2.h < L && box <= tc_.bg_box_ratio * brk && b.c < b2.l;
        if (!((dir > 0 && up) || (dir < 0 && dn)) || !can_enter(hhmm, dir)) return;
        bg_done_ = true;
        stop_dist_ = std::max(0.05 * day_atr_, dir > 0 ? b.c - b2.l + 0.25 : b2.h - b.c + 0.25);
        LOG("[TREND box_go] gap %+.2f ATR · overnight %s %.2f · break %02d:%02d c %.2f · box %.2f-%.2f · go c %.2f → %s, stop %.2f",
            gap_ / day_atr_, dir > 0 ? "high" : "low", dir > 0 ? H : L, b3.mod / 60, b3.mod % 60, b3.c, b2.l, b2.h, b.c, dir > 0 ? "LONG" : "SHORT", stop_dist_);
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "box_go_long" : "box_go_short");
    }
    // multi: fold 1-minute bars into 5-minute bars on the clock grid (09:30, 09:35, …); true with the bar when its last minute
    // completes. A gap inside a bucket restarts it (the partial bucket is dropped, like a missing research bar).
    bool multi_agg5(const Bar& b, Bar& out) {
        const int key = b.mod / 5;
        if (m5_.mod < 0 || m5_.mod / 5 != key) { m5_ = b; m5_.mod = key * 5; m5_n_ = 1; }
        else { m5_.h = std::max(m5_.h, b.h); m5_.l = std::min(m5_.l, b.l); m5_.c = b.c; m5_.v += b.v; m5_.bv += b.bv; ++m5_n_; }
        if ((b.mod + 1) / 5 == key) return false;
        const bool full = m5_n_ == 5; out = m5_; m5_.mod = -1; m5_n_ = 0;
        return full;
    }
    // 2026-11-11 legs (TrendConfig gb_* / bdh_* / mpb_*): 5-minute bars on the 09:30 grid folded from the 1-minute stream (own
    // state, so a multi gap_or_retest elsewhere is untouched); true with the completed bar when its last minute closes.
    bool leg_agg5(const Bar& b, Bar& out) {
        const int key = b.mod / 5;
        if (leg5_.mod < 0 || leg5_.mod / 5 != key) { leg5_ = b; leg5_.mod = key * 5; leg5_n_ = 1; }
        else { leg5_.h = std::max(leg5_.h, b.h); leg5_.l = std::min(leg5_.l, b.l); leg5_.c = b.c; leg5_.v += b.v; leg5_.bv += b.bv; ++leg5_n_; }
        if ((b.mod + 1) / 5 == key) return false;
        const bool full = leg5_n_ == 5; out = leg5_; leg5_.mod = -1; leg5_n_ = 0;
        return full;
    }
    static int hm_of(int hhmm) { return (hhmm / 100) * 60 + hhmm % 100; }
    void mode_gap_breakout(const Bar& b, int hhmm) {
        if (!in_rth_ || rth_open_ <= 0.0 || b.mod < 9 * 60 + 30) return;
        Bar b5; if (!leg_agg5(b, b5)) return;
        const int dec = b5.mod + 5;                                       // the decision minute = the 5-minute bar's end
        const bool have = gb_n_ > 0; const double H = gb_hi_, Lo = gb_lo_;
        gb_hi_ = have ? std::max(gb_hi_, b5.h) : b5.h; gb_lo_ = have ? std::min(gb_lo_, b5.l) : b5.l; ++gb_n_;   // fold AFTER reading
        if (!have || gb_done_ || dec < hm_of(tc_.gb_from) || dec > hm_of(tc_.gb_to) || !have_prev_ || day_atr_ <= 0.0) return;
        if (in_roll_window(b.ts)) return;
        const int dir = gap_ >= tc_.gb_gap_min_atr * day_atr_ ? 1 : gap_ <= -tc_.gb_gap_min_atr * day_atr_ ? -1 : 0;
        if (dir == 0) { gb_done_ = true; return; }
        if (!(dir > 0 ? b5.c > H : b5.c < Lo)) return;
        if (!can_enter(hhmm, dir)) return;
        gb_done_ = true; stop_dist_ = tc_.gb_stop_atr * day_atr_;
        LOG("[TREND gap_breakout] gap %+.2f (%.2f ATR), 5m %02d:%02d c %.2f beyond the RTH %s %.2f → %s, stop %.2f", gap_, gap_ / day_atr_,
            b5.mod / 60, b5.mod % 60, b5.c, dir > 0 ? "high" : "low", dir > 0 ? H : Lo, dir > 0 ? "LONG" : "SHORT", stop_dist_);
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "gap_breakout_long" : "gap_breakout_short");
    }
    void mode_bdh(const Bar& b, int hhmm) {
        if (!in_rth_ || rth_open_ <= 0.0 || b.mod < 9 * 60 + 30) return;
        if (b.mod < 9 * 60 + 45) { bdh_hi_ = bdh_n_ ? std::max(bdh_hi_, b.h) : b.h; bdh_lo_ = bdh_n_ ? std::min(bdh_lo_, b.l) : b.l; ++bdh_n_; return; }
        const int dec = b.mod + 1;                                         // the decision minute = the next bar's open
        if (bdh_done_ || bdh_n_ < 15 || dec < hm_of(tc_.bdh_from) || dec > hm_of(tc_.bdh_to) || !have_prev_ || day_atr_ <= 0.0) return;
        if (in_roll_window(b.ts)) return;
        if (std::fabs(gap_) < tc_.bdh_gap_min_atr * day_atr_) { bdh_done_ = true; return; }
        const int dir = (b.c > bdh_hi_ && gap_ > 0) ? 1 : (b.c < bdh_lo_ && gap_ < 0) ? -1 : 0;
        if (dir == 0 || !can_enter(hhmm, dir)) return;
        bdh_done_ = true;
        stop_dist_ = tc_.bdh_far_stop ? (dir > 0 ? b.c - bdh_lo_ : bdh_hi_ - b.c) : std::fabs(b.c - (bdh_hi_ + bdh_lo_) / 2.0);
        LOG("[TREND bdh] gap %+.2f (%.2f ATR), range %.2f-%.2f, 1m %02d:%02d c %.2f → %s, stop %.2f", gap_, gap_ / day_atr_, bdh_lo_, bdh_hi_,
            b.mod / 60, b.mod % 60, b.c, dir > 0 ? "LONG" : "SHORT", stop_dist_);
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "bdh_long" : "bdh_short");
    }
    void mode_mom_pullback(const Bar& b, int hhmm) {
        if (!in_rth_ || rth_open_ <= 0.0 || b.mod < 9 * 60 + 30) return;
        // VWAP exactly as the research (edge_lab DayCache::vw): typical price × volume of the RTH 1-minute bars so far — the tick VWAP
        // differs slightly and the VWAP touch decides this rule (88 % parity with the tick VWAP vs the bar VWAP, 2026-11-11)
        if (b.v > 0) { mpb_pv_ += (b.h + b.l + b.c) / 3.0 * b.v; mpb_v_ += b.v; }
        Bar b5; if (!leg_agg5(b, b5)) return;
        const int dec = b5.mod + 5;
        // the last mpb_n + 1 one-minute closes at ALL hours (m1_hist_ holds every completed 1m bar, pushed before any early return —
        // the research's er(1, N) / lag(N, cl(1,1)) read the overnight bars too, so 09:45-10:00 decisions reach back before 09:30)
        const int need = tc_.mpb_n + 1;
        if (dec < hm_of(tc_.mpb_from) || dec > hm_of(tc_.mpb_to) || day_atr_ <= 0.0 || (int)m1_hist_.size() < need) return;
        if (in_roll_window(b.ts)) return;
        const size_t k0 = m1_hist_.size() - need;
        const double mv = m1_hist_.back().c - m1_hist_[k0].c; double path = 0;
        for (size_t k = k0 + 1; k < m1_hist_.size(); ++k) path += std::fabs(m1_hist_[k].c - m1_hist_[k - 1].c);
        const double er = path > 0 ? std::fabs(mv) / path : 0.0, vw = mpb_v_ > 0 ? mpb_pv_ / mpb_v_ : vwap();
        const int ms = er >= tc_.mpb_er ? (mv > 0 ? 1 : mv < 0 ? -1 : 0) : 0;
        if (ms == 0 || vw <= 0.0 || !(ms * (b.c - vw) > 0) || !(ms * (b.c - rth_open_) > 0)) return;
        const double near = tc_.mpb_near_atr * day_atr_;
        const bool pb = ms > 0 ? (b5.l <= vw + near && b5.c > vw) : (b5.h >= vw - near && b5.c < vw);
        if (!pb || !can_enter(hhmm, ms)) return;
        stop_dist_ = tc_.mpb_stop_atr * day_atr_;
        LOG("[TREND mom_pullback] %d-min er %.2f move %+.2f, VWAP %.2f, 5m %02d:%02d l %.2f h %.2f c %.2f → %s, stop %.2f", tc_.mpb_n, er, mv, vw,
            b5.mod / 60, b5.mod % 60, b5.l, b5.h, b5.c, ms > 0 ? "LONG" : "SHORT", stop_dist_);
        emit(ms > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, ms > 0 ? "mom_pullback_long" : "mom_pullback_short");
    }
    void mode_gap_or_retest(const Bar& b, int hhmm) {
        if (!in_rth_ || rth_open_ <= 0.0 || b.mod < 9 * 60 + 30) return;
        if (tc_.gr_skip_rollwin && in_roll_window(b.ts)) return;
        if (b.mod < 9 * 60 + 45) {                                        // the 15-minute opening range: bars starting 09:30–09:40
            gr_hi_ = gr_n_ ? std::max(gr_hi_, b.h) : b.h; gr_lo_ = gr_n_ ? std::min(gr_lo_, b.l) : b.l; ++gr_n_; return;
        }
        if (gr_done_ || gr_n_ < 3 || b.mod > (tc_.gr_last_entry / 100) * 60 + tc_.gr_last_entry % 100 || !have_prev_ || day_atr_ <= 0.0) return;
        const int dir = gap_ >= tc_.gr_gap_min_atr * day_atr_ ? 1 : gap_ <= -tc_.gr_gap_min_atr * day_atr_ ? -1 : 0;
        if (dir == 0) { gr_done_ = true; return; }                       // no gap side today
        const bool hit = dir > 0 ? (b.l <= gr_hi_ && b.c > gr_hi_) : (b.h >= gr_lo_ && b.c < gr_lo_);
        if (!hit) return;
        if (tc_.gr_flow_agree && !(dir * cum_delta_ > 0.0)) return;   // order flow against the trade: keep scanning
        if (tc_.gr_min_eff > 0.0) {                                     // gap_or_retest_eff: an efficient session so far
            const double rng = std::max(day_hi_ - day_lo_, 1.0);
            if (std::fabs(b.o - rth_open_) / rng < tc_.gr_min_eff) return;   // chop: keep scanning
        }
        if (!can_enter(hhmm, dir)) return;
        gr_done_ = true;
        if (!conviction_ok(dir, "gap_or_retest")) { gr_done_ = true; return; }   // conv_size: a weak day takes no gap retest
        if (ts_.ok() && !take_skip_ok(dir, b.c, "gap_or_retest")) return;       // ts_model: the take / skip model says skip
        if (tc_.gr_path_n > 0) {                                                // path gate: a weak path into the entry spends the day
            const double pe = gr_path_eff(dir);
            if (!std::isnan(pe) && pe <= tc_.gr_path_min) {
                LOG("[TREND gap_or_retest] path gate: %d-min signed efficiency %+.2f <= %.2f — retest SKIPPED, no trade today", tc_.gr_path_n, pe, tc_.gr_path_min);
                return;
            }
            LOG("[TREND gap_or_retest] path gate: %d-min signed efficiency %s — taken", tc_.gr_path_n, std::isnan(pe) ? "n/a" : std::to_string(pe).c_str());
        }
        stop_dist_ = tc_.lf_stop_atr * day_atr_;
        if (tc_.gr_trail_r > 0.0) { gr_tr_dir_ = dir; gr_tr_ent_ = b.c; gr_tr_R_ = stop_dist_; gr_tr_best_ = b.c; gr_tr_stop_ = 0.0; gr_tr_armed_ = false; }
        LOG("[TREND gap_or_retest] gap %+.2f (%.2f ATR), OR %.2f-%.2f, bar %02d:%02d l %.2f h %.2f c %.2f → %s", gap_, gap_ / day_atr_, gr_lo_, gr_hi_,
            b.mod / 60, b.mod % 60, b.l, b.h, b.c, dir > 0 ? "LONG" : "SHORT");
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "gap_or_retest_long" : "gap_or_retest_short");
    }
    // ts_model: the take / skip model's features at a signal (src/research/meta.hpp FeatureMaker::at, the live-computable subset),
    // by name, in the model file's order. px = the signal bar's close (≈ the research's next-bar open). Unknown → NaN (sorts low).
    double take_skip_feature(const std::string& n, int dir, double px) const {
        const double atr = day_atr_, nan = std::numeric_limits<double>::quiet_NaN();
        const double onr = on_hi_ > on_lo_ ? on_hi_ - on_lo_ : 0.0, rr = day_hi_ > day_lo_ ? day_hi_ - day_lo_ : 0.0;
        if (n == "move")      return dir * (px - rth_open_) / atr;
        if (n == "gap")       return have_prev_ ? dir * (rth_open_ - prev_close_) / atr : nan;
        if (n == "on_rng")    return onr > 0 ? onr / atr : nan;
        if (n == "on_pos")    return onr > 0 ? dir * (rth_open_ - 0.5 * (on_hi_ + on_lo_)) / onr : nan;
        if (n == "on_break")  return onr > 0 ? (dir > 0 ? px - on_hi_ : on_lo_ - px) / atr : nan;
        if (n == "vwap")      return vwap_v_ > 0 ? dir * (px - vwap()) / atr : nan;
        if (n == "room_pd")   return have_prev_ ? (dir > 0 ? prev_hi_ - px : px - prev_lo_) / atr : nan;
        if (n == "pullback")  return rr > 0 ? (dir > 0 ? day_hi_ - px : px - day_lo_) / rr : nan;
        if (n == "rng_sofar") return rr / atr;
        if (n == "pret")      return have_prev2_ ? dir * (prev_close_ - prev2_close_) / atr : nan;
        if (n == "pibs")      { if (!have_prev_ || prev_hi_ <= prev_lo_) return nan; const double ibs = (prev_close_ - prev_lo_) / (prev_hi_ - prev_lo_); return dir > 0 ? ibs : 1.0 - ibs; }
        if (n == "prng")      return have_prev_ ? (prev_hi_ - prev_lo_) / atr : nan;
        if (n == "vix")       return vix_known_ ? vix_level_ : nan;
        if (n == "vixc1")     return vix_known_ ? vix_chg1_ : nan;
        if (n == "vixpct")    return vix_known_ ? vix_pct_ : nan;
        if (n == "flow")      return cum_vol_ > 0 ? dir * cum_delta_ / cum_vol_ : nan;
        if (n == "dow")       return (double)et_weekday(last_ts_);
        return nan;                                              // a feature the engine cannot compute (es_move, trend50, event, check …)
    }
    bool take_skip_ok(int dir, double px, const char* mode) {
        std::vector<float> x; x.reserve(ts_.features.size());
        for (const std::string& n : ts_.features) x.push_back((float)take_skip_feature(n, dir, px));
        const double p = ts_.predict(x);
        LOG("[TREND %s] take/skip model %+.3f R → %s", mode, p, p > 0 ? "take" : "SKIP");
        {   // the feature vector, one line, name=value in the model's order (parity checks against edge_lab's features.csv — 2026-11-02)
            std::string fv; char buf[64];
            for (size_t i = 0; i < ts_.features.size(); ++i) { snprintf(buf, sizeof buf, "%s%s=%.4f", i ? " " : "", ts_.features[i].c_str(), (double)x[i]); fv += buf; }
            LOG("[TREND %s] take/skip features dir=%d px=%.2f %s", mode, dir, px, fv.c_str());
        }
        return p > 0;
    }
    // sess_cont — see TrendConfig::sc_at. The decision is taken once, at the first 1-minute bar closing at sc_at (a missing minute
    // may push it ≤ 2 minutes later); a smaller move than sc_min_atr × ATR means no trade that day.
    void mode_sess_cont(const Bar& b, int hhmm) {
        if (sc_done_ || !in_rth_ || rth_open_ <= 0.0 || day_atr_ <= 0.0) return;
        if (b.ts < rth_open_ts_) return;                                 // yesterday's last bar closes on today's first tick — not today's
        const int at = (tc_.sc_at / 100) * 60 + tc_.sc_at % 100, end = b.mod + 1;
        if (end < at) return;
        sc_done_ = true;
        if (end > at + 2) { LOG("[TREND sess_cont] no bar closed at %02d:%02d (first bar seen ends %02d:%02d) — no decision today", at / 60, at % 60, end / 60, end % 60); return; }
        const double mv = b.c - rth_open_;
        if (std::fabs(mv) < tc_.sc_min_atr * day_atr_) {
            LOG("[TREND sess_cont] %02d:%02d move since the open %+.2f (%.2f ATR) < %.2f ATR → no trade", end / 60, end % 60, mv, mv / day_atr_, tc_.sc_min_atr);
            return;
        }
        const int dir = mv > 0 ? 1 : -1;
        if (!can_enter(hhmm, dir)) return;
        if (!conviction_ok(dir, "sess_cont")) return;
        stop_dist_ = tc_.sc_stop_atr * day_atr_;
        LOG("[TREND sess_cont] %02d:%02d move since the open %+.2f (%.2f ATR) → %s, stop %.2f", end / 60, end % 60, mv, mv / day_atr_, dir > 0 ? "LONG" : "SHORT", stop_dist_);
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "sess_cont_long" : "sess_cont_short");
    }
    // TrendConfig::drive_gap_agree / drive_prev_extreme. No prior day / no day ATR → the gap condition fails (closed).
    bool drive_context_ok(int dir) const {
        if (tc_.drive_gap_agree > 0.0 && (!have_prev_ || day_atr_ <= 0.0 || dir * gap_ < tc_.drive_gap_agree * day_atr_)) return false;
        if (tc_.drive_flow_agree && !(dir * cum_delta_ > 0.0)) return false;
        if (tc_.drive_prev_extreme > 0.0 && have_prev_ && prev_hi_ > prev_lo_) {
            const double ibs = (prev_close_ - prev_lo_) / (prev_hi_ - prev_lo_);
            if (dir > 0 ? ibs >= tc_.drive_prev_extreme : ibs <= 1.0 - tc_.drive_prev_extreme) return false;
        }
        return true;
    }
    // Thesis-exit bookkeeping for the entry about to be emitted at bar b's close (fills ≈ the next minute's open).
    void drive_arm_exit(const Bar& b) {
        drive_x_entry_mod_ = b.mod + 1; drive_x_px_ = b.c; drive_x_best_ = b.c; drive_x_risk_ = stop_dist_; drive_x_stall_done_ = false;
    }
    // TrendConfig::drive_exit_vwap / drive_exit_stall_min. Called on every 1-minute close while in a drive trade.
    // A position seeded after a restart has no entry record (drive_x_entry_mod_ < 0): only the VWAP exit applies.
    bool drive_exit_check(const Bar& b) {
        if (!tc_.drive_exit_vwap && tc_.drive_exit_stall_min <= 0) return false;
        const bool armed = drive_x_entry_mod_ >= 0 && b.mod >= drive_x_entry_mod_;
        if (armed) drive_x_best_ = pos_dir_ > 0 ? std::max(drive_x_best_, b.h) : std::min(drive_x_best_, b.l);
        if (tc_.drive_exit_vwap && (b.mod + 1) % 5 == 0 && (drive_x_entry_mod_ < 0 || b.mod / 5 >= drive_x_entry_mod_ / 5)) {
            const double vw = vwap();
            if (vw > 0 && pos_dir_ * (b.c - vw) < 0) {
                LOG("[TREND opening_drive] 5m close %.2f back through VWAP %.2f — thesis exit", b.c, vw);
                emit(OrbSignal::FLATTEN_EOD, b.c, "drive_vwap_exit");
                return true;
            }
        }
        if (tc_.drive_exit_stall_min > 0 && armed && !drive_x_stall_done_ && drive_x_risk_ > 0
            && b.mod + 1 >= drive_x_entry_mod_ + tc_.drive_exit_stall_min) {
            drive_x_stall_done_ = true;
            const double fav = pos_dir_ * (drive_x_best_ - drive_x_px_);
            if (fav < tc_.drive_exit_stall_r * drive_x_risk_) {
                LOG("[TREND opening_drive] best %+.2f < %.2f × stop %.2f after %d min — stall exit", fav, tc_.drive_exit_stall_r, drive_x_risk_, tc_.drive_exit_stall_min);
                emit(OrbSignal::FLATTEN_EOD, b.c, "drive_stall_exit");
                return true;
            }
        }
        return false;
    }
    // Conviction score 1-4 for a trade in `dir` (TrendConfig::conv_size). Uses the first 20 RTH minutes from m1_hist_; a missing input
    // scores 0 for that point, so the gate can only get stricter. Returns -1 when the 09:30–09:49 window is not complete yet.
    int conviction_score(int dir) const {
        double hi = std::numeric_limits<double>::lowest(), lo = std::numeric_limits<double>::max(), last = 0.0; int n = 0;
        for (const Bar& x : m1_hist_)
            if (x.ts >= rth_open_ts_ && x.mod >= rth_open_mod_ && x.mod < rth_open_mod_ + 20) { hi = std::max(hi, x.h); lo = std::min(lo, x.l); last = x.c; ++n; }
        if (n < 15) return -1;
        const bool gap = have_prev_ && (rth_open_ - prev_close_) * dir > 0.0;
        const bool ovn = on_open_ > 0.0 && (rth_open_ - on_open_) * dir > 0.0;
        const double rng = std::max(hi - lo, 1e-9), q = (last - lo) / rng;
        const bool pos = dir > 0 ? q >= 0.75 : q <= 0.25;
        const bool big = dir * (last - rth_open_) >= 0.35 * rng;
        return (int)gap + (int)ovn + (int)pos + (int)big;
    }
    // conv_size gate for an entry in `dir`: false = skip; sets size_mult_. Logs the score.
    bool conviction_ok(int dir, const char* mode) {
        size_mult_ = 0;
        int cm = 1;
        if (tc_.conv_size) {
            const int sc = conviction_score(dir);
            cm = sc <= 1 ? 0 : sc == 4 ? tc_.conv_mult : 1;
            LOG("[TREND %s] conviction score %d → %s", mode, sc, cm == 0 ? "no trade" : cm == 1 ? "base size" : "double size");
            if (cm == 0) return false;
        }
        int vm = 1;                                                   // VIX-change sizing (vix_size_fall / vix_size_rise)
        if (vix_known_ && (tc_.vix_size_fall < 0.0 || tc_.vix_size_rise > 0.0)) {
            if (tc_.vix_size_rise > 0.0 && vix_chg1_ >= tc_.vix_size_rise) { LOG("[TREND %s] VIX rose %+.1f%% yesterday → no trade", mode, 100 * vix_chg1_); return false; }
            if (tc_.vix_size_fall < 0.0 && vix_chg1_ <= tc_.vix_size_fall) { vm = tc_.vix_size_mult; LOG("[TREND %s] VIX fell %+.1f%% yesterday → size x%d", mode, 100 * vix_chg1_, vm); }
        }
        const int mult = cm * vm;
        if (mult > 1) size_mult_ = mult;
        return true;
    }
    // E1 confirmations (see TrendConfig::drive_score_min). Missing inputs (no prior close / no overnight open seen)
    // score 0 for that point — the gate can only get stricter, never looser.
    int drive_score(int dir, double mv, double a) const {
        double hi = std::numeric_limits<double>::lowest(), lo = std::numeric_limits<double>::max(), last = 0.0; int n = 0;
        for (const Bar& x : m1_hist_)
            if (x.ts >= rth_open_ts_ && x.mod >= rth_open_mod_ && x.mod < rth_open_mod_ + tc_.drive_minutes) { hi = std::max(hi, x.h); lo = std::min(lo, x.l); last = x.c; ++n; }   // today only
        int sc = 0;
        const bool gap = have_prev_ && (rth_open_ - prev_close_) * dir > 0.0;
        const bool ovn = on_open_ > 0.0 && (rth_open_ - on_open_) * dir > 0.0;
        bool pos = false;
        if (n > 0 && hi > lo) { const double q = (last - lo) / (hi - lo); pos = dir > 0 ? q >= 0.75 : q <= 0.25; }
        const bool big = a > 0.0 && std::fabs(mv) > tc_.drive_score_big * a;
        sc = (int)gap + (int)ovn + (int)pos + (int)big;
        LOG("[TREND opening_drive] score %d (gap %d overnight %d close-pos %d size %d; open %.2f prior close %.2f 18:00 open %.2f)",
            sc, (int)gap, (int)ovn, (int)pos, (int)big, rth_open_, prev_close_, on_open_);
        return sc;
    }
    // ── 2026-09-28 modes ────────────────────────────────────────────────────
    static int mod_of(int hhmm) { return (hhmm / 100) * 60 + hhmm % 100; }
    int mins_since_open(const Bar& b) const { return in_rth_ ? b.mod - rth_open_mod_ : -1; }   // b.mod = bar START minute
    void reset_2809_modes() {
        ort_hi_ = std::numeric_limits<double>::lowest(); ort_lo_ = std::numeric_limits<double>::max(); ort_set_ = false;
        ort_arm_ = 0; ort_age_ = 0; ort_used_long_ = ort_used_short_ = false;
        gf_done_ = false; gf_dir_ = 0;
        nb_hi_ = std::numeric_limits<double>::lowest(); nb_lo_ = std::numeric_limits<double>::max(); nb_set_ = false; nb_done_ = false;
        ib_hi_ = std::numeric_limits<double>::lowest(); ib_lo_ = std::numeric_limits<double>::max(); ib_set_ = false; ib_dir_ = 0; ib_target_ = 0.0;
        hold_done_ = false;
        ab_used_long_ = ab_used_short_ = false; vp_used_long_ = vp_used_short_ = false; vp_dir_ = 0;
        lf_used_long_ = lf_used_short_ = false;
        vr_above_ = vr_below_ = 0; vr_used_long_ = vr_used_short_ = false;
    }

    // Session end: the day's histogram becomes the prior-session profile (POC, value area).
    void finalize_profile() {
        if (vp_cur_.empty()) return;
        double total = 0.0; int poc = vp_cur_.begin()->first; double pv = -1.0;
        for (const auto& [px, v] : vp_cur_) { total += v; if (v > pv) { pv = v; poc = px; } }
        // value area: expand from the POC toward the heavier side until vp_va_frac of the volume is inside
        int lo = poc, hi = poc; double inside = pv;
        while (inside < tc_.vp_va_frac * total) {
            auto up = vp_cur_.find(hi + 1), dn = vp_cur_.find(lo - 1);
            const double uv = up != vp_cur_.end() ? up->second : -1.0, dv = dn != vp_cur_.end() ? dn->second : -1.0;
            if (uv < 0 && dv < 0) break;
            if (uv >= dv) { ++hi; inside += uv; } else { --lo; inside += dv; }
        }
        vp_poc_ = poc + 0.5; vp_vah_ = hi + 1.0; vp_val_ = (double)lo; vp_ready_ = true;
        LOG("[TREND %s] Volume profile: POC=%.1f VAH=%.1f VAL=%.1f (%.0f%% of %.0f)", tc_.mode.c_str(), vp_poc_, vp_vah_, vp_val_, 100.0 * inside / total, total);
        vp_cur_.clear(); vp_used_long_ = vp_used_short_ = false; vp_dir_ = 0;
    }
    // ── 2026-10-01 modes ────────────────────────────────────────────────────
    static bool in_hhmm(int x, int from, int to) {
        return from <= to ? (x >= from && x < to) : (x >= from || x < to);   // wraps midnight
    }
    // level_fade — a failed break of the prior-day / overnight high or low.
    void mode_level_fade(const Bar& b, int hhmm) {
        double hi, lo;
        if (tc_.level == "overnight") {
            if (hhmm < 930 || hhmm >= 1700) return;                    // the overnight range is still forming
            hi = on_hi_; lo = on_lo_; if (hi <= lo) return;
        } else { if (!have_prev_) return; hi = prev_hi_; lo = prev_lo_; }
        const double max_poke = tc_.lf_max_poke_atr > 0 ? tc_.lf_max_poke_atr * atr_ : std::numeric_limits<double>::max();
        if (!lf_used_short_ && b.h > hi && b.h - hi <= max_poke && b.c < hi && can_enter(hhmm, -1)) {
            lf_used_short_ = true; emit(OrbSignal::SELL, b.c, tc_.level + "_high_fade");
        } else if (!lf_used_long_ && b.l < lo && lo - b.l <= max_poke && b.c > lo && can_enter(hhmm, +1)) {
            lf_used_long_ = true; emit(OrbSignal::BUY, b.c, tc_.level + "_low_fade");
        }
    }
    // vwap_reclaim — a long stretch on one side of VWAP, then a close back across it.
    void mode_vwap_reclaim(const Bar& b, int hhmm) {
        if (!in_rth_ || vwap_v_ <= 0) return;
        const double vw = vwap();
        if (b.c > vw) {
            if (!vr_used_long_ && vr_below_ >= tc_.vr_min_bars && can_enter(hhmm, +1)) { vr_used_long_ = true; emit(OrbSignal::BUY, b.c, "vwap_reclaim_long"); }
            ++vr_above_; vr_below_ = 0;
        } else if (b.c < vw) {
            if (!vr_used_short_ && vr_above_ >= tc_.vr_min_bars && can_enter(hhmm, -1)) { vr_used_short_ = true; emit(OrbSignal::SELL, b.c, "vwap_reclaim_short"); }
            ++vr_below_; vr_above_ = 0;
        }
    }
    // open_scalp — see TrendConfig::os_* (paper forward test of a research setup that did NOT pass).
    void mode_open_scalp(const Bar& b, int hhmm) {
        os_c_.push_back(b.c); while (os_c_.size() > 11) os_c_.pop_front();          // every tf close, in or out of the window
        if (os_c_.size() < 11 || vwap_v_ <= 0 || atr_ <= 0 || ema20_ <= 0 || vol_hist_.size() < 20) return;
        if ((b.c - ema20_) <= tc_.os_trend_atr * atr_) return;
        double path = 0.0; for (size_t i = 1; i < os_c_.size(); ++i) path += std::fabs(os_c_[i] - os_c_[i - 1]);
        if (path <= 0.0 || std::fabs(os_c_.back() - os_c_.front()) / path <= tc_.os_eff) return;
        const double sd = vwap_sd();
        if (!(sd > 0.0) || (b.c - vwap()) <= tc_.os_vwap_sd * sd) return;
        double v20 = 0.0; for (size_t i = vol_hist_.size() - 20; i < vol_hist_.size(); ++i) v20 += vol_hist_[i];
        v20 /= 20.0; if (!(v20 > 0.0) || (double)b.v <= tc_.os_rvol * v20) return;
        if (!can_enter(hhmm, +1)) return;
        stop_dist_ = tc_.os_stop_atr * atr_;
        emit(OrbSignal::BUY, b.c, "open_scalp_long");
    }
    // range_break — a fresh close beyond a completed clock-window range.
    void mode_range_break(const Bar& b, int hhmm) {
        if (!rb_done_ || rb_hi_ <= rb_lo_ || tc_.rb_touch) return;               // rb_touch: entries come from rb_on_tick
        const double buf = tc_.rb_buffer_atr * atr_;
        const size_t n = tf_.size(); if (n < 2) return; const Bar& p = tf_[n - 2];
        const double up = rb_hi_ + buf, dn = rb_lo_ - buf;
        const int d = (!rb_used_long_ && p.c <= up && b.c > up) ? +1 : (!rb_used_short_ && p.c >= dn && b.c < dn) ? -1 : 0;
        rb_try(d, hhmm, b.c, b.ts);
    }
    // rb_touch: the first tick 1 tick beyond the completed range is the break (the research's resting stop order)
    void rb_on_tick(const OrbTick& t, int mod) {
        if (!rb_done_ || rb_hi_ <= rb_lo_ || sess_.in_position || (rb_used_long_ && rb_used_short_)) return;
        const double up = rb_hi_ + 0.25, dn = rb_lo_ - 0.25;
        const int d = (!rb_used_long_ && t.price >= up) ? +1 : (!rb_used_short_ && t.price <= dn) ? -1 : 0;
        if (d == 0) return;
        rb_try(d, (mod / 60) * 100 + mod % 60, t.price, t.ts_micros);
    }
    void rb_try(int d, int hhmm, double px, int64_t ts_us) {
        if (d == 0) return;
        const double buf = tc_.rb_buffer_atr * atr_;
        if (!tc_.wf_skip_news.empty() && wf_news_day_ < 0) {                      // once per session: a release since the prior close?
            wf_load_news();
            const int64_t today = et_day(ts_us);
            wf_news_day_ = have_prev_ && prev_day_ > 0 && wf_news_between(prev_day_ * 1440 + 960, today * 1440 + 570) ? 1 : 0;
            if (wf_news_day_ == 1) LOG("[TREND range_break] release since the prior close (wf_skip_news) — no trade this session");
        }
        if (wf_news_day_ == 1) { rb_used_long_ = rb_used_short_ = true; return; }
        if (tc_.rb_last_entry > 0 && !in_hhmm(hhmm, tc_.win_start, tc_.rb_last_entry)) {
            if (tc_.rb_touch) rb_used_long_ = rb_used_short_ = true;               // past the last entry: the order is gone for the day
            return;
        }
        if (!can_enter(hhmm, d)) return;
        if (tc_.rb_min_range_atr > 0.0 && (day_atr_ <= 0.0 || rb_hi_ - rb_lo_ < tc_.rb_min_range_atr * day_atr_)) {
            rb_used_long_ = rb_used_short_ = true;                                  // narrow range: no trade today
            LOG("[TREND range_break] range %.2f < %.2f x ATR14 %.2f — no trade today", rb_hi_ - rb_lo_, tc_.rb_min_range_atr, day_atr_);
            return;
        }
        if (tc_.rb_gap_min_atr > 0.0) {                                             // gap-side ORB: trade only the gap's direction
            const int gd = (!have_prev_ || day_atr_ <= 0.0) ? 0
                         : gap_ >= tc_.rb_gap_min_atr * day_atr_ ? 1 : gap_ <= -tc_.rb_gap_min_atr * day_atr_ ? -1 : 0;
            if (gd != d) {
                (d > 0 ? rb_used_long_ : rb_used_short_) = true;                   // that side never qualifies today
                if (tc_.rb_gap_first) rb_used_long_ = rb_used_short_ = true;        // the first break decides the day
                LOG("[TREND range_break] %s break skipped: gap %+.2f (%.2f ATR) not on that side (need %.2f ATR)",
                    d > 0 ? "long" : "short", gap_, day_atr_ > 0.0 ? gap_ / day_atr_ : 0.0, tc_.rb_gap_min_atr);
                return;
            }
        }
        if (tc_.rb_stop_atr > 0.0 && day_atr_ <= 0.0) { rb_used_long_ = rb_used_short_ = true; return; }   // no ATR = no sized stop
        if (!conviction_ok(d, "range_break")) { (d > 0 ? rb_used_long_ : rb_used_short_) = true; return; }   // conv_size: weak day
        if (tc_.rb_first_only) rb_used_long_ = rb_used_short_ = true; else (d > 0 ? rb_used_long_ : rb_used_short_) = true;
        if (tc_.rb_of_filter != 0) {
            const double of = rb_of();
            const int of_dir = of > 0 ? +1 : of < 0 ? -1 : 0;
            if (rb_bv_ <= 0.0 || of_dir == 0 || of_dir * d != tc_.rb_of_filter) {
                LOG("[TREND range_break] %s break skipped: net aggressor %+.3f (filter %+d)", d > 0 ? "long" : "short", of, tc_.rb_of_filter);
                return;
            }
        }
        stop_hint_ = tc_.rb_stop_range ? (d > 0 ? rb_lo_ - buf : rb_hi_ + buf) : 0.0;
        if (tc_.rb_stop_atr > 0.0) stop_dist_ = tc_.rb_stop_atr * day_atr_;
        if (tc_.rb_stop_mid) {                                                       // absolute stop 1 tick past the range midpoint
            const double st = (rb_hi_ + rb_lo_) / 2.0 - 0.25 * d, R = d * (px - st);
            if (!(R > 0.25)) { stop_hint_ = 0.0; stop_dist_ = 0.0; LOG("[TREND range_break] risk %.2f pts ≤ 1 tick — no trade", R); return; }
            stop_hint_ = st; stop_dist_ = R; target_px_ = 0.0;
            LOG("[TREND range_break] %s @%.2f range %.2f-%.2f stop %.2f (midpoint, %.2f pts), hold to %04d", d > 0 ? "LONG" : "SHORT", px, rb_lo_, rb_hi_, st, R, tc_.win_end);
        }
        emit(d > 0 ? OrbSignal::BUY : OrbSignal::SELL, px, d > 0 ? "range_break_long" : "range_break_short");
    }
    double rb_of() const { return rb_v_ > 0.0 ? (2.0 * rb_bv_ - rb_v_) / rb_v_ : 0.0; }
    // vwap_wave — see TrendConfig::ww_k. Side 0 = the upper band (sells), side 1 = the lower band (buys).
    void mode_vwap_wave(const Bar& b, int hhmm) {
        ++ww_q_;
        const int g = ema_f_ > ema_s_ ? 1 : -1, g_prev = ww_g_prev_; ww_g_prev_ = g;
        if (!in_rth_ || vwap_v_ <= 0) return;
        const double vw = vwap(), sd = vwap_sd(); if (!(sd > 0)) return;
        const int expire = std::max(1, tc_.ww_expire_min / tc_.tf_min);
        bool entered = false;
        for (int side = 0; side < 2; ++side) {
            const int dir = side == 0 ? -1 : 1; WwSide& w = ww_[side];
            if (w.ex && ww_q_ - w.last > expire) w.ex = w.on = false;
            const double band = vw - dir * tc_.ww_k * sd, ext = side == 0 ? b.h : b.l;
            if (-dir * (ext - band) > 0) {                                   // traded through the band
                if (!w.ex || -dir * (ext - w.top) > 0) w.top = ext;
                w.ex = true; w.last = ww_q_;
                if (-dir * (b.c - band) >= 0) w.on = false;                  // closed beyond it: wait for the close-back
                else w.on = true;
            }
            if (entered || !w.on || !(g == dir && g_prev != dir)) continue;  // the EMA cross toward VWAP
            w.on = w.ex = false;
            if (tc_.ww_last_entry > 0 && !in_hhmm(hhmm, tc_.win_start, tc_.ww_last_entry) && hhmm != tc_.ww_last_entry) continue;
            if (dir * (vw - b.c) <= 0) continue;                             // already through VWAP — not a fade any more
            if (!can_enter(hhmm, dir)) continue;
            stop_dist_ = std::max(-dir * (w.top - b.c) + 0.25, tc_.ww_min_stop);
            LOG("[TREND vwap_wave] %s @%.2f wave extreme %.2f stop %.2f pts (VWAP %.2f, band %.2f = %.1f SD x %.2f)",
                dir > 0 ? "LONG" : "SHORT", b.c, w.top, stop_dist_, vw, band, tc_.ww_k, sd);
            emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "vwap_wave_long" : "vwap_wave_short");
            entered = true;
        }
    }
    struct WwSide { bool ex = false, on = false; double top = 0.0; int last = 0; };
    WwSide ww_[2]; int ww_q_ = 0, ww_g_prev_ = 0;
    // atr_break — expansion beyond the anchor by k × ATR.
    void mode_atr_break(const Bar& b, int hhmm) {
        if (!in_rth_) return;
        const double atr = tc_.ab_day_atr ? day_atr_ : atr_; if (atr <= 0) return;
        const double anchor = tc_.ab_anchor == "prev_close" ? (have_prev_ ? prev_close_ : 0.0) : rth_open_;
        if (anchor <= 0) return;
        const double up = anchor + tc_.ab_k * atr, dn = anchor - tc_.ab_k * atr;
        const size_t n = tf_.size(); if (n < 2) return; const Bar& p = tf_[n - 2];
        if (!ab_used_long_ && p.c <= up && b.c > up && can_enter(hhmm, +1)) { ab_used_long_ = true; emit(OrbSignal::BUY, b.c, "atr_break_long"); }
        else if (!ab_used_short_ && p.c >= dn && b.c < dn && can_enter(hhmm, -1)) { ab_used_short_ = true; emit(OrbSignal::SELL, b.c, "atr_break_short"); }
    }
    // vprofile — prior-session value area: break it, or fade it toward the POC.
    void mode_vprofile(const Bar& b, int hhmm) {
        if (!vp_ready_ || !in_rth_) return;
        if (vp_dir_ != 0 && sess_.in_position) {                    // fade target: the POC
            if ((vp_dir_ > 0 && b.h >= vp_poc_) || (vp_dir_ < 0 && b.l <= vp_poc_)) { vp_dir_ = 0; emit(OrbSignal::FLATTEN_EOD, b.c, "vp_target"); }
            return;
        }
        const size_t n = tf_.size(); if (n < 2) return; const Bar& p = tf_[n - 2];
        if (tc_.vp_style == "fade") {
            const double tol = tc_.vp_tol_atr * atr_;
            if (!vp_used_short_ && b.h >= vp_vah_ - tol && b.c < vp_vah_ && can_enter(hhmm, -1)) { vp_used_short_ = true; vp_dir_ = -1; emit(OrbSignal::SELL, b.c, "vp_fade_vah"); }
            else if (!vp_used_long_ && b.l <= vp_val_ + tol && b.c > vp_val_ && can_enter(hhmm, +1)) { vp_used_long_ = true; vp_dir_ = +1; emit(OrbSignal::BUY, b.c, "vp_fade_val"); }
        } else {
            if (!vp_used_long_ && p.c <= vp_vah_ && b.c > vp_vah_ && can_enter(hhmm, +1)) { vp_used_long_ = true; emit(OrbSignal::BUY, b.c, "vp_break_vah"); }
            else if (!vp_used_short_ && p.c >= vp_val_ && b.c < vp_val_ && can_enter(hhmm, -1)) { vp_used_short_ = true; emit(OrbSignal::SELL, b.c, "vp_break_val"); }
        }
    }
    // hold — beta exposure: one entry at a clock time, exit at the window end (check_eod), day filters.
    static int et_day_of_month(int64_t ts_us) {
        time_t tt = static_cast<time_t>(ts_us / 1'000'000LL); struct tm g; gmtime_r(&tt, &g);
        time_t et = tt - (time_t)us_et_offset(g) * 3600; struct tm e; gmtime_r(&et, &e); return e.tm_mday;
    }
    // the quarterly roll window (research convention, src/research/bars.hpp roll_dates / rollwin): roll Thursday = 8 days before the
    // third Friday of Mar / Jun / Sep / Dec; window = roll − 3 … roll + 6 calendar days, by the ET date of the bar
    static bool in_roll_window(int64_t ts_us) {
        time_t tt = static_cast<time_t>(ts_us / 1'000'000LL); struct tm g; gmtime_r(&tt, &g);
        time_t et = tt - (time_t)us_et_offset(g) * 3600; struct tm e; gmtime_r(&et, &e);
        const int64_t day = (int64_t)(et / 86400);                   // ET calendar day number
        for (int y = e.tm_year + 1900 - 1; y <= e.tm_year + 1900 + 1; ++y)
            for (int m : {3, 6, 9, 12}) {
                struct tm f{}; f.tm_year = y - 1900; f.tm_mon = m - 1; f.tm_mday = 15; f.tm_hour = 12;
                time_t ft = timegm(&f); struct tm w; gmtime_r(&ft, &w);
                const int to_fri = (5 - w.tm_wday + 7) % 7;               // first Friday on or after the 15th = the third Friday
                const int64_t fri = (int64_t)(ft / 86400) + to_fri, roll = fri - 8;
                if (day >= roll - 3 && day <= roll + 6) return true;
            }
        return false;
    }
    static int et_weekday(int64_t ts_us) {   // 0 = Sunday … 6 = Saturday
        time_t tt = static_cast<time_t>(ts_us / 1'000'000LL); struct tm g; gmtime_r(&tt, &g);
        time_t et = tt - (time_t)us_et_offset(g) * 3600; struct tm e; gmtime_r(&et, &e); return e.tm_wday;
    }
    // fear-day filters (TrendConfig::hold_prev_*): false when one is set and the prior day fails it or is unknown
    bool hold_prev_ok() const {
        const bool any = tc_.hold_prev_body_max != 0.0 || tc_.hold_prev_range_min > 0.0 || tc_.hold_prev_down || tc_.hold_dip_atr > 0.0;
        if (!any) return true;
        if (!have_prev_ || day_atr_ <= 0.0) return false;
        if (tc_.hold_prev_body_max != 0.0 && (prev_close_ - prev_open_) / day_atr_ > tc_.hold_prev_body_max) return false;
        if (tc_.hold_prev_range_min > 0.0 && (prev_hi_ - prev_lo_) / day_atr_ < tc_.hold_prev_range_min) return false;
        if (tc_.hold_prev_down && !(prev_close_ < prev_open_)) return false;
        return true;
    }
    // Daily-context filters on the RTH close history (close_hist_, newest last = the prior session).
    // false when one is set and the history is too short or fails it.
    bool vix_gate_ok(double vmin, double rise, double pct, bool any_of, const char* who, bool quiet = false) const {
        const bool any = vmin > 0.0 || rise > 0.0 || pct > 0.0;
        if (!any) return true;
        if (!vix_known_) { if (!quiet) LOG("[TREND %s] VIX gate set but no VIX regime for this day — no entry", who); return false; }
        int set = 0, ok = 0;
        if (vmin > 0.0) { ++set; if (vix_level_ >= vmin) ++ok; }
        if (rise > 0.0) { ++set; if (vix_chg5_ >= rise) ++ok; }
        if (pct > 0.0)  { ++set; if (vix_pct_ >= pct) ++ok; }
        const bool pass = any_of ? ok > 0 : ok == set;
        if (!pass && !quiet) LOG("[TREND %s] VIX gate: level %.1f chg5 %+.2f pct %.2f — no entry", who, vix_level_, vix_chg5_, vix_pct_);
        return pass;
    }
    // Conviction stack: units for THIS entry (0 = not configured → config qty). Decided from the same prior-session
    // and VIX state the entry filters read; the executor caps it with qty_max.
    int stack_units(int dir) const {
        if (tc_.stack_wc_units == 0 && tc_.stack_vix_units == 0 && tc_.stack_both_units == 0) return 0;
        bool wc = false;
        if (have_prev_ && prev_hi_ > prev_lo_) {
            const double ibs = (prev_close_ - prev_lo_) / (prev_hi_ - prev_lo_);
            wc = dir > 0 ? ibs <= tc_.stack_wc_ibs : ibs >= 1.0 - tc_.stack_wc_ibs;
        }
        const bool vix_set = tc_.stack_vix_min > 0.0 || tc_.stack_vix_rise_min > 0.0 || tc_.stack_vix_pct_min > 0.0;
        const bool vx = vix_set && vix_gate_ok(tc_.stack_vix_min, tc_.stack_vix_rise_min, tc_.stack_vix_pct_min, true, "stack", true);
        const int u = 1 + (wc ? tc_.stack_wc_units : 0) + (vx ? tc_.stack_vix_units : 0) + ((wc && vx) ? tc_.stack_both_units : 0);
        LOG("[TREND hold] conviction stack: %d unit(s) (weak close %s, VIX fear %s)", u, wc ? "yes" : "no", vx ? "yes" : "no");
        return u;
    }
    // hold_combo3: number of the three daily signals that are on (0 = no entry); long only.
    int combo3_units() const {
        if (!have_prev_ || day_atr_ <= 0.0 || prev_hi_ <= prev_lo_) return 0;
        const double ibs = (prev_close_ - prev_lo_) / (prev_hi_ - prev_lo_);
        const bool weak = (ibs <= tc_.combo_ibs || (have_prev2_ && prev_close_ < prev2_lo_)) && vix_known_ && vix_level_ >= tc_.combo_vix_min;
        const double body = (prev_close_ - prev_open_) / day_atr_, rng = (prev_hi_ - prev_lo_) / day_atr_;
        const bool bigdown = body <= -1.0, widedown = rng >= 1.5 && prev_close_ < prev_open_;
        const int u = (int)weak + (int)bigdown + (int)widedown;
        LOG("[TREND hold] combo3: weak close %s (ibs %.2f, vix %.1f%s), big down %s (body %.2f ATR), wide down %s (range %.2f ATR) → %d unit(s)",
            weak ? "yes" : "no", ibs, vix_level_, vix_known_ ? "" : " unknown", bigdown ? "yes" : "no", body, widedown ? "yes" : "no", rng, u);
        return u;
    }
    bool hold_vix_ok() const { return vix_gate_ok(tc_.hold_vix_min, tc_.hold_vix_rise_min, tc_.hold_vix_pct_min, tc_.hold_vix_any, "hold"); }
    // hold_weak_any: "any sign of weakness" — the fear-day filters (hold_prev_ok) OR the daily-context weakness filters,
    // then the trend filters and the VIX gate (hold_daily_ok applies those with weak_ok counted under OR).
    bool hold_any_weak_ok(int dir) const {
        const bool fear_set = tc_.hold_prev_body_max != 0.0 || tc_.hold_prev_range_min > 0.0 || tc_.hold_prev_down;
        const bool fear_ok = fear_set && hold_prev_ok();
        if (fear_ok) return hold_trend_and_vix_ok(dir);
        return hold_daily_ok(dir);
    }
    bool hold_trend_and_vix_ok(int dir) const {
        const size_t n = close_hist_.size();
        if (tc_.hold_donchian > 0) {
            if (n < (size_t)tc_.hold_donchian + 1) return false;
            double hi = std::numeric_limits<double>::lowest(), lo = std::numeric_limits<double>::max();
            for (int k = 1; k <= tc_.hold_donchian; ++k) { hi = std::max(hi, close_hist_[n - 1 - k]); lo = std::min(lo, close_hist_[n - 1 - k]); }
            if (dir > 0 ? !(prev_close_ > hi) : !(prev_close_ < lo)) return false;
        }
        if (tc_.hold_above_sma > 0) {
            if (n < (size_t)tc_.hold_above_sma) return false;
            double sum = 0.0; for (int k = 0; k < tc_.hold_above_sma; ++k) sum += close_hist_[n - 1 - k];
            if (dir > 0 ? !(prev_close_ > sum / tc_.hold_above_sma) : !(prev_close_ < sum / tc_.hold_above_sma)) return false;
        }
        return hold_vix_ok();
    }
    // Weakness filters (IBS / streak / RSI(2); fear-body lives in hold_prev_ok) — AND by default, OR with hold_weak_any —
    // then the trend filters (Donchian / SMA, always AND) and the VIX gate.
    bool hold_daily_ok(int dir) const {
        const bool any = tc_.hold_prev_ibs_max > 0.0 || tc_.hold_down_streak > 0 || tc_.hold_rsi2_max > 0.0 || tc_.hold_donchian > 0 || tc_.hold_above_sma > 0;
        if (!any) return hold_vix_ok();
        if (!have_prev_ || close_hist_.empty()) return false;
        const size_t n = close_hist_.size();
        int weak_set = 0, weak_ok = 0;
        LOG("[TREND hold] prior day: hi=%.2f lo=%.2f close=%.2f ibs=%.3f closes=%zu atr=%.1f", prev_hi_, prev_lo_, prev_close_,
            prev_hi_ > prev_lo_ ? (prev_close_ - prev_lo_) / (prev_hi_ - prev_lo_) : -1.0, n, day_atr_);   // diagnostics (validation 2026-10-11)
        if (tc_.hold_prev_ibs_max > 0.0) {
            ++weak_set;
            if (prev_hi_ > prev_lo_) {
                const double ibs = (prev_close_ - prev_lo_) / (prev_hi_ - prev_lo_);
                if (dir > 0 ? ibs <= tc_.hold_prev_ibs_max : ibs >= 1.0 - tc_.hold_prev_ibs_max) ++weak_ok;
            }
        }
        if (tc_.hold_down_streak > 0) {
            ++weak_set;
            if (n >= (size_t)tc_.hold_down_streak + 1) {
                bool run = true;
                for (int k = 0; k < tc_.hold_down_streak && run; ++k) {
                    const double a = close_hist_[n - 1 - k], b = close_hist_[n - 2 - k];
                    if (dir > 0 ? !(a < b) : !(a > b)) run = false;
                }
                if (run) ++weak_ok;
            }
        }
        if (tc_.hold_rsi2_max > 0.0) {
            ++weak_set;
            if (n < 10) LOG("[TREND hold] rsi2 filter: %zu closes of history (needs 10) — not counted", n);   // alpha ½ converges in ~10 closes; a shorter history over-fires (replay check 2026-10-11)
            else {
                double up = 0.0, dn = 0.0; bool first = true;
                for (size_t i = 1; i < n; ++i) {                      // Wilder RSI(2), EMA alpha 1/2 seeded on the first change
                    const double d = close_hist_[i] - close_hist_[i - 1]; const double u = d > 0 ? d : 0.0, v = d < 0 ? -d : 0.0;
                    if (first) { up = u; dn = v; first = false; } else { up += (u - up) * 0.5; dn += (v - dn) * 0.5; }
                }
                const double rsi = dn <= 0.0 ? 100.0 : 100.0 - 100.0 / (1.0 + up / dn);
                if (dir > 0 ? rsi <= tc_.hold_rsi2_max : rsi >= 100.0 - tc_.hold_rsi2_max) ++weak_ok;
                else LOG("[TREND hold] rsi2 filter: RSI(2)=%.1f over %zu closes — not weak", rsi, n);
            }
        }
        if (weak_set > 0 && !(tc_.hold_weak_any ? weak_ok > 0 : weak_ok == weak_set)) return false;
        if (tc_.hold_donchian > 0) {
            if (n < (size_t)tc_.hold_donchian + 1) return false;
            double hi = std::numeric_limits<double>::lowest(), lo = std::numeric_limits<double>::max();
            for (int k = 1; k <= tc_.hold_donchian; ++k) { hi = std::max(hi, close_hist_[n - 1 - k]); lo = std::min(lo, close_hist_[n - 1 - k]); }
            if (dir > 0 ? !(prev_close_ > hi) : !(prev_close_ < lo)) return false;
        }
        if (tc_.hold_above_sma > 0) {
            if (n < (size_t)tc_.hold_above_sma) return false;
            double sum = 0.0; for (int k = 0; k < tc_.hold_above_sma; ++k) sum += close_hist_[n - 1 - k];
            const double sma = sum / tc_.hold_above_sma;
            if (dir > 0 ? !(prev_close_ > sma) : !(prev_close_ < sma)) return false;
        }
        return hold_vix_ok();
    }
public:
    // +1 / −1 when the prior RTH session was an up / down trend day (TrendConfig::hold_trend_fade), else 0
    int prev_trend_day_dir() const {
        if (!have_prev_ || day_atr_ <= 0.0 || prev_hi_ <= prev_lo_) return 0;
        const double rng = prev_hi_ - prev_lo_, body = prev_close_ - prev_open_;
        if (rng < tc_.htd_range_min * day_atr_ || std::fabs(body) < tc_.htd_body_min * day_atr_) return 0;
        const double from_ext = body > 0 ? (prev_hi_ - prev_close_) / rng : (prev_close_ - prev_lo_) / rng;
        return from_ext <= tc_.htd_close_frac ? (body > 0 ? 1 : -1) : 0;
    }
    // noise-band σ at session minute mi over the stored sessions; < 0 when history is short
    double nm_sigma(int mi) const {
        if ((int)nm_hist_.size() < tc_.nm_days || mi < 0 || mi >= kNmMinutes) return -1.0;
        double sum = 0; int n = 0;
        for (const auto& d : nm_hist_) if ((int)d.size() == kNmMinutes && d[mi] >= 0.0) { sum += d[mi]; ++n; }
        return n * 2 >= tc_.nm_days ? sum / n : -1.0;
    }
    int nm_history_days() const { return (int)nm_hist_.size(); }
private:
    void mode_noise(const Bar& b, int hhmm) {
        if (!in_rth_ || !have_prev_ || rth_open_ <= 0.0 || tc_.nm_check_min <= 0) return;
        const int mi = b.mod - rth_open_mod_;                 // bar START minute; it closes at mi + 1
        if (mi < 0 || (mi + 1) % tc_.nm_check_min != 0) return;
        const double sg = nm_sigma(mi); if (sg <= 0.0) return;
        const double ub = std::max(rth_open_, prev_close_) * (1.0 + sg), lb = std::min(rth_open_, prev_close_) * (1.0 - sg);
        const double vw = vwap() > 0.0 ? vwap() : b.c;
        if (sess_.in_position) {
            if (pos_dir_ > 0 && b.c < std::max(ub, vw)) emit(OrbSignal::FLATTEN_EOD, b.c, "noise_exit_long");
            else if (pos_dir_ < 0 && b.c > std::min(lb, vw)) emit(OrbSignal::FLATTEN_EOD, b.c, "noise_exit_short");
            return;
        }
        if (b.c > ub && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "noise_long");
        else if (b.c < lb && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "noise_short");
    }
    void mode_hold(const Bar& b, int hhmm) {
        if (sess_.in_position || hold_done_) return;
        if (tc_.hold_dip_atr > 0.0) {                        // dip entry: open − k × ATR, from the entry time to hold_dip_until
            if (mod_of(hhmm) <= mod_of(tc_.hold_entry_hhmm) || mod_of(hhmm) > mod_of(tc_.hold_dip_until) || !in_rth_) return;
            const int dir = tc_.hold_dir < 0 ? -1 : 1;
            if (tc_.hold_weak_any ? !hold_any_weak_ok(dir) : (!hold_prev_ok() || !hold_daily_ok(dir))) { hold_done_ = true; return; }
            const double lvl = rth_open_ - dir * tc_.hold_dip_atr * day_atr_;
            if (dir > 0 ? b.l > lvl : b.h < lvl) return;
            hold_done_ = true;
            last_units_ = stack_units(dir);
            if (can_enter(hhmm, dir)) emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "hold_dip_long" : "hold_dip_short");
            return;
        }
        // the first completed bar at/after the entry time (within 5 minutes of it)
        const int diff = mod_of(hhmm) - mod_of(tc_.hold_entry_hhmm);
        if (diff < 0 || diff > 5) return;
        hold_done_ = true;                                   // one attempt per session
        if (tc_.hold_trend_fade) {
            const int td = prev_trend_day_dir(); if (td == 0) return;
            const int dir = -td; last_units_ = 0;
            LOG("[TREND hold] prior session was a %s trend day — fading it", td > 0 ? "up" : "down");
            if (can_enter(hhmm, dir)) emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "trend_fade_long" : "trend_fade_short");
            return;
        }
        if (tc_.hold_combo3) {
            const int u = combo3_units(); if (u == 0) return;
            last_units_ = tc_.combo_stack ? u : 0;           // 0 = the config qty
            if (can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "hold_combo3");
            return;
        }
        if (!tc_.hold_weak_any) {
            if (!hold_prev_ok()) return;
            if (!hold_daily_ok(tc_.hold_dir < 0 ? -1 : 1)) return;
        } else if (!hold_any_weak_ok(tc_.hold_dir < 0 ? -1 : 1)) return;
        if (tc_.hold_tom) { const int d = et_day_of_month(b.ts); if (!(d >= 28 || d <= 3)) return; }
        if (tc_.hold_dow > 0 && et_weekday(b.ts) != tc_.hold_dow) return;
        if (tc_.hold_pre_event && !(tc_.hold_pre_event_fomc_only ? fomc_next_day_ : event_next_day_)) return;
        if (tc_.hold_up_day && in_rth_ && !(last_px_ > rth_open_)) return;
        const int dir = tc_.hold_dir < 0 ? -1 : 1;
        last_units_ = stack_units(dir);
        if (can_enter(hhmm, dir)) emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, dir > 0 ? "hold_long" : "hold_short");
        else LOG("[TREND hold] entry skipped at %04d: in_position=%d halted=%d trades_today=%d/%d in_window=%d htf_gate=%d",
                 hhmm, (int)sess_.in_position, (int)sess_.risk_halted, sess_.trades_today, risk_.max_daily_trades,
                 (int)in_window(hhmm), (int)(tc_.htf_tf_min > 0));
    }
    // orb_retest — the fib lesson applied to ORB: enter on the pullback, not the break.
    void mode_orb_retest(const Bar& b, int hhmm) {
        const int m = mins_since_open(b); if (m < 0) return;
        if (m < tc_.ort_minutes) { ort_hi_ = std::max(ort_hi_, b.h); ort_lo_ = std::min(ort_lo_, b.l); return; }
        if (!ort_set_) { ort_set_ = ort_hi_ > ort_lo_; if (!ort_set_) return; }
        if (ort_arm_ == 0) {                                   // wait for the break
            if (b.c > ort_hi_ && !ort_used_long_)  { ort_arm_ = +1; ort_age_ = 0; }
            else if (b.c < ort_lo_ && !ort_used_short_) { ort_arm_ = -1; ort_age_ = 0; }
            return;
        }
        ++ort_age_;
        const double tol = tc_.ort_tol_atr * atr_;
        if (ort_arm_ > 0) {
            if (b.c < ort_hi_ || ort_age_ > tc_.ort_max_bars) { ort_arm_ = 0; return; }       // failed break / too old
            const bool touched = b.l <= ort_hi_ + tol;                                          // pulled back to the edge
            if (touched && b.c > ort_hi_ && can_enter(hhmm, +1)) { ort_used_long_ = true; ort_arm_ = 0; emit(OrbSignal::BUY, b.c, "orb_retest_long"); }
        } else {
            if (b.c > ort_lo_ || ort_age_ > tc_.ort_max_bars) { ort_arm_ = 0; return; }
            const bool touched = b.h >= ort_lo_ - tol;
            if (touched && b.c < ort_lo_ && can_enter(hhmm, -1)) { ort_used_short_ = true; ort_arm_ = 0; emit(OrbSignal::SELL, b.c, "orb_retest_short"); }
        }
    }
    // gap_fade — the mirror of gap_go.
    void mode_gap_fade(const Bar& b, int hhmm) {
        if (!have_prev_) return;
        const int m = mins_since_open(b); if (m < 0) return;
        if (gf_dir_ != 0 && sess_.in_position) {               // strategy-owned target: the gap is (mostly) filled
            const double target = prev_close_ + (1.0 - tc_.gf_fill_frac) * gap_;
            if ((gf_dir_ < 0 && b.l <= target) || (gf_dir_ > 0 && b.h >= target)) { gf_dir_ = 0; emit(OrbSignal::FLATTEN_EOD, b.c, "gap_filled"); }
            return;
        }
        if (gf_done_ || std::fabs(gap_) < tc_.gf_min_pts || m < tc_.gf_wait_min) return;
        if (gap_ > 0 && b.c < b.o && b.c < rth_open_ && can_enter(hhmm, -1)) { gf_done_ = true; gf_dir_ = -1; emit(OrbSignal::SELL, b.c, "gap_fade_short"); }
        else if (gap_ < 0 && b.c > b.o && b.c > rth_open_ && can_enter(hhmm, +1)) { gf_done_ = true; gf_dir_ = +1; emit(OrbSignal::BUY, b.c, "gap_fade_long"); }
    }
    // news_break — the release's own range, then its break.
    void mode_news_break(const Bar& b, int hhmm) {
        if (tc_.nb_event_only && !event_day_) return;
        const int start = mod_of(tc_.nb_hhmm), bm = b.mod;
        if (bm < start) return;
        if (bm < start + tc_.nb_range_min) { nb_hi_ = std::max(nb_hi_, b.h); nb_lo_ = std::min(nb_lo_, b.l); return; }
        if (!nb_set_) { nb_set_ = nb_hi_ > nb_lo_; if (!nb_set_) return; }
        if (nb_done_ || bm >= start + tc_.nb_window_min) return;
        if (b.c > nb_hi_ && can_enter(hhmm, +1)) { nb_done_ = true; emit(OrbSignal::BUY, b.c, "news_break_long"); }
        else if (b.c < nb_lo_ && can_enter(hhmm, -1)) { nb_done_ = true; emit(OrbSignal::SELL, b.c, "news_break_short"); }
    }
    // ib_break — initial balance with an extension target owned by the strategy.
    void mode_ib_break(const Bar& b, int hhmm) {
        const int m = mins_since_open(b); if (m < 0) return;
        if (m < tc_.ib_minutes) { ib_hi_ = std::max(ib_hi_, b.h); ib_lo_ = std::min(ib_lo_, b.l); return; }
        if (!ib_set_) { ib_set_ = ib_hi_ > ib_lo_ && (ib_hi_ - ib_lo_) >= tc_.ib_min_atr * atr_; if (!ib_set_) return; }
        const double rng = ib_hi_ - ib_lo_;
        if (ib_dir_ != 0 && sess_.in_position) {
            if ((ib_dir_ > 0 && b.h >= ib_target_) || (ib_dir_ < 0 && b.l <= ib_target_)) { ib_dir_ = 0; emit(OrbSignal::FLATTEN_EOD, b.c, "ib_target"); }
            return;
        }
        if (b.c > ib_hi_ && can_enter(hhmm, +1)) { ib_dir_ = +1; ib_target_ = ib_hi_ + tc_.ib_ext * rng; emit(OrbSignal::BUY, b.c, "ib_break_long"); }
        else if (b.c < ib_lo_ && can_enter(hhmm, -1)) { ib_dir_ = -1; ib_target_ = ib_lo_ - tc_.ib_ext * rng; emit(OrbSignal::SELL, b.c, "ib_break_short"); }
    }

    void mode_gap(const Bar& b, int hhmm) {
        if (!in_rth_ || !have_prev_ || gap_done_) return;
        const int mod = (hhmm / 100) * 60 + hhmm % 100;
        if (mod < rth_open_mod_ + tc_.gap_wait_min) return;
        gap_done_ = true;
        if (std::fabs(gap_) < tc_.gap_min_pts) { LOG("[TREND gap_go] gap %.2f < %.2f — no trade", gap_, tc_.gap_min_pts); return; }
        const double filled = (gap_ > 0) ? (rth_open_ - day_lo_) : (day_hi_ - rth_open_);
        if (filled >= tc_.gap_fill_frac * std::fabs(gap_)) { LOG("[TREND gap_go] gap %.2f already %.0f%% filled — no trade", gap_, 100 * filled / std::fabs(gap_)); return; }
        if (gap_ > 0 && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "gap_and_go_long");
        else if (gap_ < 0 && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "gap_and_go_short");
    }
    void mode_pdhl(const Bar& b, int hhmm) {
        double hi, lo;
        if (tc_.level == "overnight") { hi = on_hi_; lo = on_lo_; if (hi <= lo) return; }
        else { if (!have_prev_) return; hi = prev_hi_; lo = prev_lo_; }
        if ((int)vol_hist_.size() < tc_.vol_avg_bars + 1) return;
        double avg = 0; for (size_t i = vol_hist_.size() - 1 - tc_.vol_avg_bars; i < vol_hist_.size() - 1; ++i) avg += vol_hist_[i];
        avg /= tc_.vol_avg_bars;
        if (b.v < tc_.vol_mult * avg) return;
        const size_t n = tf_.size(); if (n < 2) return; const Bar& p = tf_[n - 2];
        if (p.c <= hi && b.c > hi && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, tc_.level + "_high_break");
        else if (p.c >= lo && b.c < lo && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, tc_.level + "_low_break");
    }
    void mode_squeeze(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); if ((int)n < tc_.bb_len + 1) return;
        double mean = 0; for (size_t i = n - tc_.bb_len; i < n; ++i) mean += tf_[i].c; mean /= tc_.bb_len;
        double var = 0; for (size_t i = n - tc_.bb_len; i < n; ++i) var += (tf_[i].c - mean) * (tf_[i].c - mean); var /= tc_.bb_len;
        const double sd = std::sqrt(var);
        const double bb_up = mean + tc_.bb_mult * sd, bb_dn = mean - tc_.bb_mult * sd;
        const double kc_up = ema20_ + tc_.kc_mult * atr_, kc_dn = ema20_ - tc_.kc_mult * atr_;
        const bool inside = bb_up < kc_up && bb_dn > kc_dn;
        if (inside) { ++squeeze_count_; return; }
        const bool was_squeezed = squeeze_count_ >= tc_.squeeze_bars;
        squeeze_count_ = 0;
        if (!was_squeezed) return;
        if (b.c > bb_up && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "squeeze_break_long");
        else if (b.c < bb_dn && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "squeeze_break_short");
    }
    void mode_supertrend(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); if ((int)n < tc_.st_len + 1) return;
        const double mid = (b.h + b.l) / 2.0;
        double up = mid - tc_.st_mult * atr_, dn = mid + tc_.st_mult * atr_;
        const Bar& p = tf_[n - 2];
        if (st_dir_ != 0) {
            if (p.c > st_up_) up = std::max(up, st_up_);
            if (p.c < st_dn_) dn = std::min(dn, st_dn_);
        }
        int dir = st_dir_;
        if (st_dir_ >= 0 && b.c < up) dir = -1;
        else if (st_dir_ <= 0 && b.c > dn) dir = 1;
        else if (st_dir_ == 0) dir = b.c > mid ? 1 : -1;
        const bool flipped = (dir != st_dir_) && st_dir_ != 0;
        st_up_ = up; st_dn_ = dn; st_dir_ = dir;
        if (flipped && sess_.in_position && tc_.exit_on_flip && pos_dir_ != dir) {
            reenter_dir_ = dir;                                   // stop-and-reverse once the host reports flat
            emit(OrbSignal::FLATTEN_EOD, b.c, "supertrend_flip"); return;
        }
        if (!flipped && !(reenter_dir_ != 0 && reenter_dir_ == dir)) return;
        if (dir > 0 && can_enter(hhmm, +1)) { emit(OrbSignal::BUY, b.c, flipped ? "supertrend_up" : "supertrend_reenter_up"); reenter_dir_ = 0; }
        else if (dir < 0 && can_enter(hhmm, -1)) { emit(OrbSignal::SELL, b.c, flipped ? "supertrend_down" : "supertrend_reenter_down"); reenter_dir_ = 0; }
    }
    void mode_nr7(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); if ((int)n < tc_.nr_n + 2) return;
        // was the PREVIOUS bar the narrowest of the last nr_n bars ending at it?
        const Bar& p = tf_[n - 2];
        const double pr = p.h - p.l; bool narrowest = true;
        for (size_t i = n - 1 - tc_.nr_n; i < n - 2; ++i) if (tf_[i].h - tf_[i].l <= pr) { narrowest = false; break; }
        if (!narrowest) return;
        if (b.c > p.h && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "nr" + std::to_string(tc_.nr_n) + "_break_up");
        else if (b.c < p.l && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "nr" + std::to_string(tc_.nr_n) + "_break_down");
    }
    void mode_rs(const Bar& b, int hhmm) {
        const int L = tc_.rs_lookback_min;
        if ((int)m1_hist_.size() < L + 1 || (int)ref_closes_.size() < L + 1 || ema_f_ <= 0) return;
        const double nq_r = 1e4 * (b.c / m1_hist_[m1_hist_.size() - 1 - L].c - 1.0);
        const double es_r = 1e4 * (ref_closes_.back() / ref_closes_[ref_closes_.size() - 1 - L] - 1.0);
        const double spread = nq_r - es_r;
        if (spread >= tc_.rs_min_bp && nq_r > 0 && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "nq_leads_es_up");
        else if (spread <= -tc_.rs_min_bp && nq_r < 0 && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "nq_leads_es_down");
    }
    void mode_tod(const Bar& b, int hhmm) {
        if (tod_done_ || hhmm < tc_.tod_hhmm) return;
        const int end = tc_.tod_hhmm + tc_.tod_window_min;   // window compare in HHMM space is fine for < 60-minute windows
        if (hhmm >= end) { tod_done_ = true; return; }
        const int L = tc_.tod_lookback_min;
        if ((int)m1_hist_.size() < L + 1 || atr_ <= 0) return;
        const double mv = b.c - m1_hist_[m1_hist_.size() - 1 - L].c;
        if (std::fabs(mv) < tc_.tod_min_atr * atr_) return;
        if (tc_.tod_min_er > 0.0) {                                   // efficiency of the lookback: |net| / Σ|Δclose| over L steps
            double path = 0.0; const size_t n = m1_hist_.size();
            for (size_t k = n - L; k < n; ++k) path += std::fabs(m1_hist_[k].c - m1_hist_[k - 1].c);
            path += std::fabs(b.c - m1_hist_[n - 1].c);
            if (path <= 0.0 || std::fabs(mv) / path < tc_.tod_min_er) { tod_done_ = true; return; }
        }
        const int dir = mv > 0 ? 1 : -1;
        if (tc_.tod_vwap_agree) { const double vw = vwap(); if (vw <= 0.0 || dir * (b.c - vw) <= 0.0) { tod_done_ = true; return; } }
        if (tc_.tod_open_agree && (rth_open_ <= 0.0 || dir * (b.c - rth_open_) <= 0.0)) { tod_done_ = true; return; }
        tod_done_ = true;
        if (tc_.tod_stop_atr > 0.0 && day_atr_ > 0.0) stop_dist_ = tc_.tod_stop_atr * day_atr_;
        if (dir > 0 && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "tod_continuation_long");
        else if (dir < 0 && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "tod_continuation_short");
    }

    // ── families added 2026-09-21 ───────────────────────────────────────────
    // trend_day: after td_check_min minutes of RTH decide once per day whether this
    // is a trend day — net move ≥ td_min_atr×ATR from the open AND ≥ td_vwap_frac of
    // minute closes on one side of VWAP. Then every pullback to VWAP / the fast EMA
    // that closes back with the trend is an entry (bounded by max_daily_trades).
    void recognise_trend_day(const Bar& b, int /*hhmm*/) {
        if (!in_rth_ || td_done_ || atr_ <= 0) return;
        if (b.mod < rth_open_mod_ + tc_.td_check_min) return;
        td_done_ = true;
        const double mv = b.c - rth_open_;
        const int dir = std::fabs(mv) >= tc_.td_min_atr * atr_ ? (mv > 0 ? 1 : -1) : 0;
        // side-of-VWAP consistency measured against the candidate direction
        int ok = 0, n = 0;
        for (size_t i = 0; i < vwap_hist_.size() && i < m1_hist_.size(); ++i) {
            const size_t k = m1_hist_.size() - vwap_hist_.size() + i; if (k >= m1_hist_.size()) continue;
            const double vw = vwap_hist_[i]; if (vw <= 0) continue; ++n;
            if ((dir > 0 && m1_hist_[k].c > vw) || (dir < 0 && m1_hist_[k].c < vw)) ++ok;
        }
        const double frac = n ? (double)ok / n : 0.0;
        td_dir_ = (dir != 0 && frac >= tc_.td_vwap_frac) ? dir : 0;
        LOG("[TREND trend_day] after %dm: move %+.2f (atr %.2f) vwap-side %.0f%% → %s", tc_.td_check_min, mv, atr_,
            100 * frac, td_dir_ > 0 ? "UP trend day" : td_dir_ < 0 ? "DOWN trend day" : "not a trend day");
    }
    void mode_trend_day(const Bar& b, int hhmm) {
        if (td_dir_ == 0 || !in_rth_) return;
        const double ref = tc_.td_pullback == "ema" ? ema_f_ : vwap(); if (ref <= 0) return;
        const double tol = tc_.vwap_tol_atr * atr_;
        if (td_dir_ > 0 && b.l <= ref + tol && b.c > ref && b.c > b.o && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "trend_day_pullback_long");
        else if (td_dir_ < 0 && b.h >= ref - tol && b.c < ref && b.c < b.o && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "trend_day_pullback_short");
    }
    // failed_breakout (turtle soup): a close outside the donchian_n channel arms a
    // fade; if within fb_bars the close comes back inside, enter against the break.
    void mode_failed_breakout(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); const int N = tc_.donchian_n;
        if ((int)n < N + 2) return;
        double hh = std::numeric_limits<double>::lowest(), ll = std::numeric_limits<double>::max();
        for (size_t i = n - 1 - N; i < n - 1; ++i) { hh = std::max(hh, tf_[i].h); ll = std::min(ll, tf_[i].l); }
        if (fb_dir_ != 0) {
            ++fb_age_;
            if (fb_age_ > tc_.fb_bars) { fb_dir_ = 0; fb_age_ = 0; }
            else if (fb_dir_ > 0 && b.c < fb_level_) { fb_dir_ = 0; if (can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "failed_break_high"); return; }
            else if (fb_dir_ < 0 && b.c > fb_level_) { fb_dir_ = 0; if (can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "failed_break_low"); return; }
        }
        if (fb_dir_ == 0) {
            if (b.c > hh) { fb_dir_ = 1; fb_level_ = hh; fb_age_ = 0; }
            else if (b.c < ll) { fb_dir_ = -1; fb_level_ = ll; fb_age_ = 0; }
        }
    }
    // keltner_ride: enter on a close outside the Keltner channel, ride while closes
    // hold beyond the mid-line; a close back through ema20 flattens (exit_on_flip).
    void mode_keltner(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); if (n < 22) return;
        const double up = ema20_ + tc_.kc_mult * atr_, dn = ema20_ - tc_.kc_mult * atr_;
        if (sess_.in_position && tc_.exit_on_flip && ((pos_dir_ > 0 && b.c < ema20_) || (pos_dir_ < 0 && b.c > ema20_))) {
            emit(OrbSignal::FLATTEN_EOD, b.c, "keltner_mid_cross"); return;
        }
        const Bar& p = tf_[n - 2];
        if (p.c <= up && b.c > up && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "keltner_break_up");
        else if (p.c >= dn && b.c < dn && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "keltner_break_down");
    }
    // ichimoku: tenkan/kijun midpoints; the cloud that applies to this bar was
    // drawn ichi_kijun bars ago. Entry = close crosses kijun with close beyond the cloud.
    double mid_range(size_t end_excl, int len) const {
        double hh = std::numeric_limits<double>::lowest(), ll = std::numeric_limits<double>::max();
        for (size_t i = end_excl - len; i < end_excl; ++i) { hh = std::max(hh, tf_[i].h); ll = std::min(ll, tf_[i].l); }
        return (hh + ll) / 2.0;
    }
    void mode_ichimoku(const Bar& b, int hhmm) {
        const size_t n = tf_.size();
        if ((int)n < tc_.ichi_senkou + tc_.ichi_kijun + 2) return;
        const double kijun = mid_range(n, tc_.ichi_kijun), kijun_prev = mid_range(n - 1, tc_.ichi_kijun);
        const size_t back = n - tc_.ichi_kijun;                                   // cloud for this bar
        const double span_a = (mid_range(back, tc_.ichi_tenkan) + mid_range(back, tc_.ichi_kijun)) / 2.0;
        const double span_b = mid_range(back, tc_.ichi_senkou);
        const double cloud_top = std::max(span_a, span_b), cloud_bot = std::min(span_a, span_b);
        if (sess_.in_position && tc_.exit_on_flip && ((pos_dir_ > 0 && b.c < kijun) || (pos_dir_ < 0 && b.c > kijun))) {
            emit(OrbSignal::FLATTEN_EOD, b.c, "kijun_cross"); return;
        }
        const Bar& p = tf_[n - 2];
        if (p.c <= kijun_prev && b.c > kijun && b.c > cloud_top && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "ichimoku_kijun_up");
        else if (p.c >= kijun_prev && b.c < kijun && b.c < cloud_bot && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "ichimoku_kijun_down");
    }
    // roc_momentum: rate of change over roc_bars in ATR units; enter when it is
    // both large and a fresh roc_hi_bars extreme (momentum accelerating, not fading).
    void mode_roc(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); if ((int)n < tc_.roc_bars + tc_.roc_hi_bars + 1) return;
        auto roc_at = [&](size_t i) { return (tf_[i].c - tf_[i - tc_.roc_bars].c) / atr_; };
        const double r = roc_at(n - 1);
        double hi = std::numeric_limits<double>::lowest(), lo = std::numeric_limits<double>::max();
        for (size_t i = n - 1 - tc_.roc_hi_bars; i < n - 1; ++i) { const double x = roc_at(i); hi = std::max(hi, x); lo = std::min(lo, x); }
        if (r >= tc_.roc_min_atr && r > hi && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "roc_new_high");
        else if (r <= -tc_.roc_min_atr && r < lo && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "roc_new_low");
    }
    // delta_trend: price makes a dt_bars high AND the session's cumulative delta
    // (aggressor buys − sells) makes a dt_bars high on the same bar. Price high
    // without delta high is a divergence and blocks the entry.
    void mode_delta(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); if ((int)n < tc_.dt_bars + 2 || !in_rth_) return;
        const size_t need = (size_t)tc_.dt_bars * tc_.tf_min;
        if (delta_hist_.size() < need) return;
        double ph = std::numeric_limits<double>::lowest(), pl = std::numeric_limits<double>::max();
        for (size_t i = n - 1 - tc_.dt_bars; i < n - 1; ++i) { ph = std::max(ph, tf_[i].h); pl = std::min(pl, tf_[i].l); }
        // delta_hist_ holds the cumulative delta at each PRIOR minute close (this
        // bar's minute is appended after the tf close); cum_delta_ is live.
        double dh = std::numeric_limits<double>::lowest(), dl = std::numeric_limits<double>::max();
        for (size_t i = delta_hist_.size() - need; i < delta_hist_.size(); ++i) { dh = std::max(dh, delta_hist_[i]); dl = std::min(dl, delta_hist_[i]); }
        const double d = cum_delta_;
        if (b.c > ph && d > dh && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "price_delta_high");
        else if (b.c < pl && d < dl && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "price_delta_low");
    }
    // fib_pullback: last impulse = extreme-to-extreme over fib_swing_bars in the
    // direction of the EMA trend; a bar that dips into the fib_lo..fib_hi retrace
    // zone and closes above the prior bar's high resumes the impulse.
    void mode_fib(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); if ((int)n < tc_.fib_swing_bars + 2 || ema_f_ <= 0 || ema_s_ <= 0) return;
        const bool up = ema_f_ > ema_s_, dn = ema_f_ < ema_s_;
        size_t ilo = n - 1 - tc_.fib_swing_bars, ihi = ilo;
        for (size_t i = n - 1 - tc_.fib_swing_bars; i < n - 1; ++i) { if (tf_[i].l < tf_[ilo].l) ilo = i; if (tf_[i].h > tf_[ihi].h) ihi = i; }
        const Bar& p = tf_[n - 2];
        if (up && ihi > ilo) {                                    // impulse low → high
            const double rng = tf_[ihi].h - tf_[ilo].l; if (rng < atr_) return;
            const double z_hi = tf_[ihi].h - tc_.fib_lo * rng, z_lo = tf_[ihi].h - tc_.fib_hi * rng;
            if (p.l <= z_hi && p.l >= z_lo && b.c > p.h && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "fib_retrace_long");
        } else if (dn && ilo > ihi) {                             // impulse high → low
            const double rng = tf_[ihi].h - tf_[ilo].l; if (rng < atr_) return;
            const double z_lo = tf_[ilo].l + tc_.fib_lo * rng, z_hi = tf_[ilo].l + tc_.fib_hi * rng;
            if (p.h >= z_lo && p.h <= z_hi && b.c < p.l && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "fib_retrace_short");
        }
    }
    // vwap_fade (mean reversion): the previous close stretched ≥ mr_dev_atr×ATR
    // from VWAP and this bar closes back toward it → fade. Target: VWAP ± mr_target_atr.
    void mode_vwap_fade(const Bar& b, int hhmm) {
        if (!in_rth_ || vwap_v_ <= 0) return;
        const double vw = vwap(); const size_t n = tf_.size(); if (n < 3) return;
        if (sess_.in_position && std::fabs(b.c - vw) <= tc_.mr_target_atr * atr_) { emit(OrbSignal::FLATTEN_EOD, b.c, "vwap_target"); return; }
        const Bar& p = tf_[n - 2];
        const double dev = tc_.mr_dev_atr * atr_;
        if (p.c >= vw + dev && b.c < p.c && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "vwap_fade_short");
        else if (p.c <= vw - dev && b.c > p.c && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "vwap_fade_long");
    }
    // band_fade (mean reversion): close outside the Bollinger band, then a close
    // back inside → fade toward the band mid; a close through the mid is the target.
    void mode_band_fade(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); if ((int)n < tc_.bb_len + 2) return;
        double mean = 0; for (size_t i = n - tc_.bb_len; i < n; ++i) mean += tf_[i].c; mean /= tc_.bb_len;
        double var = 0; for (size_t i = n - tc_.bb_len; i < n; ++i) var += (tf_[i].c - mean) * (tf_[i].c - mean); var /= tc_.bb_len;
        const double sd = std::sqrt(var); const double up = mean + tc_.bb_mult * sd, dn = mean - tc_.bb_mult * sd;
        if (sess_.in_position && ((pos_dir_ > 0 && b.c >= mean) || (pos_dir_ < 0 && b.c <= mean))) { emit(OrbSignal::FLATTEN_EOD, b.c, "band_mid_target"); return; }
        const Bar& p = tf_[n - 2];
        if (p.c > up && b.c < up && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "band_fade_short");
        else if (p.c < dn && b.c > dn && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "band_fade_long");
    }
    // rsi2_pullback (Connors): RSI(rsi_len) oversold with the close above the slow
    // EMA → long (mirror); exit when RSI crosses back through rsi_exit.
    double rsi(int len) const {
        const size_t n = tf_.size(); if ((int)n < len + 1) return 50.0;
        double g = 0, l = 0;
        for (size_t i = n - len; i < n; ++i) { const double d = tf_[i].c - tf_[i - 1].c; if (d > 0) g += d; else l -= d; }
        if (g + l <= 0) return 50.0;
        return 100.0 * g / (g + l);
    }
    void mode_rsi2(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); if ((int)n < tc_.ema_slow + 2 || ema_s_ <= 0) return;
        const double r = rsi(tc_.rsi_len);
        if (sess_.in_position && ((pos_dir_ > 0 && r >= tc_.rsi_exit) || (pos_dir_ < 0 && r <= tc_.rsi_exit))) { emit(OrbSignal::FLATTEN_EOD, b.c, "rsi_exit"); return; }
        if (r <= tc_.rsi_buy && b.c > ema_s_ && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "rsi2_oversold_in_uptrend");
        else if (r >= tc_.rsi_sell && b.c < ema_s_ && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "rsi2_overbought_in_downtrend");
    }
    // ema_ribbon: fast/mid/slow EMAs fully stacked (fast>mid>slow, or the mirror)
    // — a stricter trend filter than ema_pullback's single fast/slow cross. Entry
    // is a pullback to the MID line that closes back through the touching bar's
    // extreme, same shape as ema_pullback. Unstacking flattens (exit_on_flip).
    void mode_ema_ribbon(const Bar& b, int hhmm) {
        const size_t n = tf_.size();
        if ((int)n < tc_.ribbon_slow + 6) return;
        const bool up = ema_rf_ > ema_rm_ && ema_rm_ > ema_rs_;
        const bool dn = ema_rf_ < ema_rm_ && ema_rm_ < ema_rs_;
        if (sess_.in_position && tc_.exit_on_flip && ((pos_dir_ > 0 && !up) || (pos_dir_ < 0 && !dn))) {
            emit(OrbSignal::FLATTEN_EOD, b.c, "ribbon_unstack"); return;
        }
        if (!up && !dn) return;
        const double tol = tc_.pullback_tol_atr * atr_;
        bool touched = false; double trig_hi = 0, trig_lo = 0;
        for (int k = 2; k <= tc_.pullback_lookback + 1 && (int)n - k >= 0; ++k) {
            const Bar& x = tf_[n - k];
            if (up && x.l <= ema_rm_ + tol) { touched = true; trig_hi = std::max(trig_hi, x.h); }
            if (dn && x.h >= ema_rm_ - tol) { touched = true; trig_lo = (trig_lo == 0) ? x.l : std::min(trig_lo, x.l); }
        }
        if (!touched) return;
        if (up && b.c > trig_hi && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "ribbon_pullback_long");
        else if (dn && trig_lo > 0 && b.c < trig_lo && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "ribbon_pullback_short");
    }
    // thrust_fade (climax exhaustion): thrust_bars consecutive same-direction
    // closes covering ≥ thrust_min_atr×ATR mark a parabolic run in the LAST
    // completed bar of the window; a bar that fails to extend the run's extreme
    // and closes back thrust_retrace_frac of the way through that bar's range
    // fades it. Pure price action — no band, VWAP or oscillator involved, which
    // is what makes it distinct from vwap_fade / band_fade / rsi2_pullback.
    void mode_thrust_fade(const Bar& b, int hhmm) {
        const size_t n = tf_.size(); const int T = tc_.thrust_bars;
        if ((int)n < T + 2 || atr_ <= 0) return;
        if (sess_.in_position) {
            const double tgt = tc_.thrust_target_atr * atr_;
            if ((pos_dir_ > 0 && b.c >= thrust_entry_ref_ + tgt) || (pos_dir_ < 0 && b.c <= thrust_entry_ref_ - tgt)) {
                emit(OrbSignal::FLATTEN_EOD, b.c, "thrust_target"); return;
            }
        }
        bool up_run = true, dn_run = true;
        for (size_t i = n - 1 - T; i < n - 1; ++i) {
            if (tf_[i].c <= tf_[i].o) up_run = false;
            if (tf_[i].c >= tf_[i].o) dn_run = false;
        }
        const Bar& last = tf_[n - 2];                       // last completed thrust-candidate bar
        const Bar& first = tf_[n - 1 - T];
        const double run = last.c - first.o;
        const bool thrust_up = up_run && run >= tc_.thrust_min_atr * atr_;
        const bool thrust_dn = dn_run && -run >= tc_.thrust_min_atr * atr_;
        if (!thrust_up && !thrust_dn) return;
        const double rng = last.h - last.l; if (rng <= 0) return;
        if (thrust_up && b.h <= last.h && b.c < last.h - tc_.thrust_retrace_frac * rng && can_enter(hhmm, -1)) {
            thrust_entry_ref_ = b.c; emit(OrbSignal::SELL, b.c, "thrust_exhaustion_fade_short");
        } else if (thrust_dn && b.l >= last.l && b.c > last.l + tc_.thrust_retrace_frac * rng && can_enter(hhmm, +1)) {
            thrust_entry_ref_ = b.c; emit(OrbSignal::BUY, b.c, "thrust_exhaustion_fade_long");
        }
    }

    // ── tape (order-flow) modes ──────────────────────────────────────────────
    static double buy_share(const Bar& b) { return b.v > 0 ? b.bv / b.v : 0.5; }
    // average volume of the n completed bars BEFORE the current one (vol_hist_ already holds it)
    double avg_vol_prior(int n) const {
        if (n <= 0 || (int)vol_hist_.size() < n + 1) return 0.0;
        double s = 0; for (size_t i = vol_hist_.size() - 1 - n; i < vol_hist_.size() - 1; ++i) s += vol_hist_[i];
        return s / n;
    }
    // absorption_reversal: heavy volume, no progress at the end of a move → the passive side is
    // absorbing; fade when the next bar(s) close back through the absorption bar's midpoint.
    void mode_absorption(const Bar& b, int hhmm) {
        if (abs_dir_ != 0) {
            const int d = abs_dir_;
            if (++abs_age_ > tc_.abs_arm_bars) { abs_dir_ = 0; }
            else if (d > 0 && b.c < abs_mid_ && can_enter(hhmm, -1)) { abs_dir_ = 0; emit(OrbSignal::SELL, b.c, "absorption_fade_short"); return; }
            else if (d < 0 && b.c > abs_mid_ && can_enter(hhmm, +1)) { abs_dir_ = 0; emit(OrbSignal::BUY, b.c, "absorption_fade_long"); return; }
            if (abs_dir_ != 0) return;
        }
        const size_t n = tf_.size(); const int L = tc_.abs_move_bars;
        if ((int)n < L + 2) return;
        const double avg = avg_vol_prior(tc_.vol_avg_bars); if (avg <= 0) return;
        if (b.v < tc_.abs_vol_mult * avg || (b.h - b.l) > tc_.abs_max_range_atr * atr_) return;
        const double move = b.c - tf_[n - 1 - L].c, share = buy_share(b);
        if (move >= tc_.abs_min_move_atr * atr_ && (tc_.abs_delta_min <= 0 || share >= tc_.abs_delta_min)) {
            abs_dir_ = +1; abs_mid_ = (b.h + b.l) / 2.0; abs_age_ = 0;
        } else if (-move >= tc_.abs_min_move_atr * atr_ && (tc_.abs_delta_min <= 0 || share <= 1.0 - tc_.abs_delta_min)) {
            abs_dir_ = -1; abs_mid_ = (b.h + b.l) / 2.0; abs_age_ = 0;
        }
    }
    // delta_divergence: a new N-bar price high the N-bar delta sum does not confirm, with sellers
    // on the breakout bar itself → fade short (mirror long).
    void mode_delta_div(const Bar& b, int hhmm) {
        const size_t n = tf_.size(), m = bar_delta_hist_.size(); const int N = tc_.dd_bars;
        if (N < 2 || (int)n < 2 * N + 1 || (int)m < 2 * N + 1) return;
        double hh = std::numeric_limits<double>::lowest(), ll = std::numeric_limits<double>::max();
        for (size_t i = n - 1 - N; i < n - 1; ++i) { hh = std::max(hh, tf_[i].h); ll = std::min(ll, tf_[i].l); }
        auto wsum = [&](size_t end_excl) { double s = 0; for (size_t i = end_excl - N; i < end_excl; ++i) s += bar_delta_hist_[i]; return s; };
        const double cur = wsum(m);
        double wmax = std::numeric_limits<double>::lowest(), wmin = std::numeric_limits<double>::max();
        for (size_t e = m - N; e < m; ++e) { const double w = wsum(e); wmax = std::max(wmax, w); wmin = std::min(wmin, w); }
        const double bd = bar_delta_hist_.back();
        if (b.h > hh && cur < wmax && bd <= 0 && can_enter(hhmm, -1)) emit(OrbSignal::SELL, b.c, "delta_divergence_short");
        else if (b.l < ll && cur > wmin && bd >= 0 && can_enter(hhmm, +1)) emit(OrbSignal::BUY, b.c, "delta_divergence_long");
    }
    // volume_burst: a high-volume bar closing near its extreme with the aggressors on that side →
    // continuation in the burst's direction (optionally only with the EMA trend).
    void mode_volume_burst(const Bar& b, int hhmm) {
        const double avg = avg_vol_prior(tc_.vol_avg_bars);
        if (avg <= 0 || b.v < tc_.vb_vol_mult * avg) return;
        const double rng = b.h - b.l; if (rng <= 0) return;
        const double loc = (b.c - b.l) / rng, share = buy_share(b);
        const bool up_ok = !tc_.vb_trend_agree || ema_f_ > ema_s_, dn_ok = !tc_.vb_trend_agree || ema_f_ < ema_s_;
        if (loc >= tc_.vb_close_loc && share >= tc_.vb_delta_min && up_ok && can_enter(hhmm, +1))
            emit(OrbSignal::BUY, b.c, "volume_burst_long");
        else if (loc <= 1.0 - tc_.vb_close_loc && share <= 1.0 - tc_.vb_delta_min && dn_ok && can_enter(hhmm, -1))
            emit(OrbSignal::SELL, b.c, "volume_burst_short");
    }


    // ══ absorption_zone (2026-10-07) ═════════════════════════════════════════════════════════════
    static constexpr double kAzTick = 0.25;
    struct AzArm { int idx = -1; int type = 0; double zl = 0, zh = 0, ext = 0, vol = 0; bool div = false; };
    struct AzZone { int dir = 0; double zl = 0, zh = 0; int stops = 0; double vol = 0; };
    // a level vote: +1 Trend, -1 Balance, 0 none
    struct AzVotes { int v[5] = {0, 0, 0, 0, 0}; int trend() const { int n = 0; for (int x : v) n += x > 0; return n; }
                     int balance() const { int n = 0; for (int x : v) n += x < 0; return n; } };
    void az_reset_day() {
        az_or_hi_ = std::numeric_limits<double>::lowest(); az_or_lo_ = std::numeric_limits<double>::max();
        az_or_done_ = false; az_or_break_dir_ = 0; az_touch_vwap_since_break_ = false;
        az_last_close_side_ = 0; az_vwap_crosses_ = 0; az_cd_peak_ = 0.0; az_cd_last_sign_ = 0; az_cd_flips_ = 0;
        az_daytype_ = 0; az_daytype_dir_ = 0; az_c30_ = az_c60_ = false; az_votes_str_ = "-";
        az_vw_tf_.clear(); az_arm_[0] = az_arm_[1] = AzArm{}; az_day_R_ = 0.0;
        az_zones_.clear(); az_closes_.clear();
        // anchored VWAPs: the session that just closed becomes "prior day"; restart the current-day anchors
        az_pdh_pv_ = az_cur_hi_pv_; az_pdh_v_ = az_cur_hi_v_; az_pdl_pv_ = az_cur_lo_pv_; az_pdl_v_ = az_cur_lo_v_;
        az_cur_hi_pv_ = az_cur_hi_v_ = az_cur_lo_pv_ = az_cur_lo_v_ = 0.0;
        az_cur_hi_ = std::numeric_limits<double>::lowest(); az_cur_lo_ = std::numeric_limits<double>::max();
    }
    void az_anchor_tick(const OrbTick& t, bool rth) {
        const double v = (double)t.size, pv = t.price * v;
        // week anchor: resets when the CME week rolls (Sunday 18:00 ET = Monday 00:00 after a +6 h shift)
        { time_t tt = (time_t)(t.ts_micros / 1'000'000LL); struct tm g; gmtime_r(&tt, &g);
          const int64_t et = (int64_t)tt - us_et_offset(g) * 3600LL + 6 * 3600LL;
          const int64_t days = et >= 0 ? et / 86400 : (et - 86399) / 86400;
          const int64_t wk = (days + 3) / 7;
          if (wk != az_week_) { az_week_ = wk; az_wk_pv_ = az_wk_v_ = 0.0; } }
        az_wk_pv_ += pv; az_wk_v_ += v; az_pdh_pv_ += pv; az_pdh_v_ += v; az_pdl_pv_ += pv; az_pdl_v_ += v;
        if (rth) {   // current-day high / low anchors restart whenever a new extreme prints
            if (t.price > az_cur_hi_) { az_cur_hi_ = t.price; az_cur_hi_pv_ = az_cur_hi_v_ = 0.0; }
            if (t.price < az_cur_lo_) { az_cur_lo_ = t.price; az_cur_lo_pv_ = az_cur_lo_v_ = 0.0; }
        }
        az_cur_hi_pv_ += pv; az_cur_hi_v_ += v; az_cur_lo_pv_ += pv; az_cur_lo_v_ += v;
    }
    double vwap_sd() const {
        if (vwap_v_ <= 0) return 0.0;
        const double m = vwap_pv_ / vwap_v_; return std::sqrt(std::max(0.0, vwap_pv2_ / vwap_v_ - m * m));
    }
    double az_slope() const {   // (vwap now - vwap 6 tf bars ago) / ATR
        if (az_vw_tf_.size() < 7 || atr_ <= 0) return 0.0;
        return (az_vw_tf_.back() - az_vw_tf_[az_vw_tf_.size() - 7]) / atr_;
    }
    // the five day-type votes, scored on the bar that just closed
    AzVotes az_score(const Bar& b) const {
        AzVotes r;
        if (vp_ready_ && vp_vah_ > vp_val_) r.v[0] = (rth_open_ > vp_vah_ || rth_open_ < vp_val_) ? 1 : -1;
        if (az_closes_.size() >= 2 && az_or_done_) {
            const double c1 = az_closes_[az_closes_.size() - 1], c2 = az_closes_[az_closes_.size() - 2];
            if ((c1 > az_or_hi_ && c2 > az_or_hi_) || (c1 < az_or_lo_ && c2 < az_or_lo_)) r.v[1] = 1;
            else if (day_hi_ > az_or_hi_ && day_lo_ < az_or_lo_) r.v[1] = -1;
        }
        const double sl = std::fabs(az_slope());
        if (az_vw_tf_.size() >= 7) r.v[2] = sl >= tc_.az_slope_trend ? 1 : (sl < tc_.az_slope_balance ? -1 : 0);
        const int pdir = b.c > rth_open_ ? 1 : (b.c < rth_open_ ? -1 : 0);
        const int cds = cum_delta_ > 0 ? 1 : (cum_delta_ < 0 ? -1 : 0);
        if (pdir != 0 && cds == pdir && std::fabs(cum_delta_) >= 0.6 * az_cd_peak_) r.v[3] = 1;
        else if (az_cd_flips_ >= 2) r.v[3] = -1;
        if (az_or_break_dir_ != 0 && !az_touch_vwap_since_break_) r.v[4] = 1;
        else if (az_vwap_crosses_ >= 2) r.v[4] = -1;
        return r;
    }
    void az_classify(const Bar& b, bool at60) {
        const AzVotes v = az_score(b);
        const bool inside_or = b.c <= az_or_hi_ && b.c >= az_or_lo_;
        int label = 3, dir = 0;                                         // 1 trend, 2 balance, 3 neutral
        if (v.trend() >= 3 && az_or_break_dir_ != 0 && !inside_or) { label = 1; dir = az_or_break_dir_; }
        else if (v.balance() >= 3) label = 2;
        if (at60) {
            const double avg = avg_vol_prior(20);
            if (az_daytype_ == 1 && inside_or) { label = 2; dir = 0; }
            else if (az_daytype_ == 2 && !inside_or && avg > 0 && std::fabs(cum_delta_) >= tc_.az_surge_mult * avg) {
                label = 1; dir = b.c > az_or_hi_ ? 1 : -1;
            }
        }
        az_daytype_ = label; az_daytype_dir_ = dir;
        char buf[64]; std::snprintf(buf, sizeof buf, "%d,%d,%d,%d,%d", v.v[0], v.v[1], v.v[2], v.v[3], v.v[4]);
        az_votes_str_ = buf;
        LOG("[TREND absorption_zone] day type @%d min: %s%s votes(open,OR,slope,cumdelta,pullback)=[%s] T=%d B=%d slope=%.2f cd=%.0f",
            at60 ? 60 : 30, label == 1 ? "TREND" : label == 2 ? "BALANCE" : "NEUTRAL",
            label == 1 ? (dir > 0 ? " up" : " down") : "", buf, v.trend(), v.balance(), az_slope(), cum_delta_);
    }
    // day-type bookkeeping on every RTH tf close (before any setup logic)
    void az_track(const Bar& b) {
        const int m = mins_since_open(b); if (m < 0) return;
        const double vw = vwap();
        az_vw_tf_.push_back(vw); if (az_vw_tf_.size() > 200) az_vw_tf_.pop_front();
        az_closes_.push_back(b.c); if (az_closes_.size() > 200) az_closes_.pop_front();
        if (m < tc_.az_or_bars * tc_.tf_min) { az_or_hi_ = std::max(az_or_hi_, b.h); az_or_lo_ = std::min(az_or_lo_, b.l); }
        else {
            az_or_done_ = true;
            if (az_or_break_dir_ == 0) {
                if (b.c > az_or_hi_) az_or_break_dir_ = 1; else if (b.c < az_or_lo_) az_or_break_dir_ = -1;
            } else if ((az_or_break_dir_ > 0 && b.l <= vw) || (az_or_break_dir_ < 0 && b.h >= vw)) az_touch_vwap_since_break_ = true;
        }
        const int side = b.c > vw ? 1 : (b.c < vw ? -1 : 0);
        if (side != 0) { if (az_last_close_side_ != 0 && side != az_last_close_side_) ++az_vwap_crosses_; az_last_close_side_ = side; }
        az_cd_peak_ = std::max(az_cd_peak_, std::fabs(cum_delta_));
        const int cs = cum_delta_ > 0 ? 1 : (cum_delta_ < 0 ? -1 : 0);
        if (cs != 0) { if (az_cd_last_sign_ != 0 && cs != az_cd_last_sign_) ++az_cd_flips_; az_cd_last_sign_ = cs; }
        const int end = m + tc_.tf_min;                             // minutes since open at this bar's close
        if (tc_.az_daytype) {
            if (!az_c30_ && end >= 30) { az_c30_ = true; az_classify(b, false); }
            if (!az_c60_ && end >= 60) { az_c60_ = true; az_classify(b, true); }
        }
    }
    int az_levels_near(double lo, double hi, double tol) const {
        int n = 0;
        auto near = [&](double x) { return x > 0 && x >= lo - tol && x <= hi + tol; };
        if (vp_ready_) { n += near(vp_poc_); n += near(vp_vah_); n += near(vp_val_); }
        if (have_prev_) { n += near(prev_hi_); n += near(prev_lo_); }
        if (on_hi_ > on_lo_) { n += near(on_hi_); n += near(on_lo_); }
        if (az_pdh_v_ > 0) n += near(az_pdh_pv_ / az_pdh_v_);
        if (az_pdl_v_ > 0) n += near(az_pdl_pv_ / az_pdl_v_);
        if (az_wk_v_ > 0)  n += near(az_wk_pv_ / az_wk_v_);
        return n;
    }
    void mode_az(const Bar& b, int hhmm) {
        if (!in_rth_) return;
        az_track(b);
        const double vw = vwap(), sd = vwap_sd(), tol = tc_.az_tol * atr_;
        az_ema200_ = az_ema200_ <= 0 ? b.c : az_ema200_ + (2.0 / (tc_.az_ema_slow + 1)) * (b.c - az_ema200_);
        if (vw <= 0 || sd <= 0) return;
        const size_t n = tf_.size();
        // trailing exit (trend trades, az_exit=trail, after target 1)
        if (sess_.in_position && az_pos_dir_ != 0 && !az_exit_sent_ && az_type_ == 1 && tc_.az_exit == "trail" && az_t1_hit_) {
            if ((az_pos_dir_ > 0 && b.c < ema20_) || (az_pos_dir_ < 0 && b.c > ema20_)) { az_exit("az_trail_ema20", b.c); return; }
        }
        if (sess_.in_position) return;
        const bool want_trend = tc_.az_setups != "balance", want_bal = tc_.az_setups != "trend";
        // which setup runs today
        int type = 0, bias = 0;                                     // type 1 trend-pullback, 2 balance-fade
        if (tc_.az_daytype) {
            if (az_daytype_ == 1 && want_trend) { type = 1; bias = az_daytype_dir_; }
            else if (az_daytype_ == 2 && want_bal) type = 2;
        }
        const int avg_n = 20; const double avg = avg_vol_prior(avg_n);
        if (avg <= 0) return;
        const double delta = 2.0 * b.bv - b.v;
        for (int dir : {1, -1}) {
            AzArm& a = az_arm_[dir > 0 ? 0 : 1];
            // candidate zones for this direction
            int t = type, bdir = bias;
            if (!tc_.az_daytype) { t = 0; }
            auto zone_for = [&](int ty, double& zl, double& zh) -> bool {
                if (ty == 1) {
                    if (std::fabs(vw - ema20_) > tc_.az_zone_width * atr_) return false;
                    zl = std::min(vw, ema20_) - tol; zh = std::max(vw, ema20_) + tol; return true;
                }
                const double band = dir > 0 ? vw - 2.0 * sd : vw + 2.0 * sd;
                zl = band - tol; zh = band + tol; return true;
            };
            std::vector<int> types;
            if (tc_.az_daytype) { if (t != 0) types.push_back(t); }
            else { if (want_trend) types.push_back(1); if (want_bal) types.push_back(2); }
            // 1) trigger an armed setup
            if (a.idx >= 0) {
                const int age = (int)az_bar_idx_ - a.idx;
                const bool trig = dir > 0 ? (b.c > a.zh && delta > 0) : (b.c < a.zl && delta < 0);
                if (age > tc_.az_trigger_window) a = AzArm{};
                else if (trig) { az_try_enter(dir, a, b, hhmm, vw, sd); a = AzArm{}; continue; }
            }
            // 2) absorption on this bar
            for (int ty : types) {
                if (tc_.az_daytype && ty == 1 && bdir != dir) continue;          // trend day: OR-break side only
                double zl, zh; if (!zone_for(ty, zl, zh)) continue;
                const bool touch = dir > 0 ? (b.l <= zh && b.l >= zl - tol) : (b.h >= zl && b.h <= zh + tol);
                if (!touch) continue;
                const bool vol_ok = b.v >= tc_.az_vol_mult * avg;
                const bool flow_ok = dir > 0 ? delta <= -tc_.az_delta_thresh * b.v : delta >= tc_.az_delta_thresh * b.v;
                const bool held = dir > 0 ? b.c >= zl : b.c <= zh;
                if (!(vol_ok && flow_ok && held)) continue;
                // divergence vs the prior swing (bars before the absorption window)
                bool div = false;
                const int k0 = (int)n - 1 - tc_.az_absorb_bars, k1 = k0 - tc_.az_swing_bars;
                if (k1 >= 0 && (int)az_cd_tf_.size() == (int)n) {
                    int sw = k1; for (int k = k1; k < k0; ++k) if (dir > 0 ? tf_[k].l < tf_[sw].l : tf_[k].h > tf_[sw].h) sw = k;
                    const double ext = dir > 0 ? b.l : b.h, swp = dir > 0 ? tf_[sw].l : tf_[sw].h;
                    const double beyond = dir > 0 ? swp - ext : ext - swp;
                    div = beyond > 0 && beyond < tc_.az_div_ticks * kAzTick &&
                          (dir > 0 ? az_cd_tf_.back() > az_cd_tf_[sw] : az_cd_tf_.back() < az_cd_tf_[sw]);
                }
                const double ext = dir > 0 ? b.l : b.h;
                if (a.idx >= 0 && a.type == ty) {                                // extend: absorption on consecutive bars
                    a.ext = dir > 0 ? std::min(a.ext, ext) : std::max(a.ext, ext);
                    a.idx = (int)az_bar_idx_; a.vol = std::max(a.vol, b.v); a.div = a.div || div;
                } else {
                    a = AzArm{}; a.idx = (int)az_bar_idx_; a.type = ty; a.zl = zl; a.zh = zh; a.ext = ext; a.vol = b.v; a.div = div;
                }
                LOG("[TREND absorption_zone] absorption %s %s zone=[%.2f,%.2f] vol=%.0f (avg %.0f) delta=%.0f div=%d",
                    dir > 0 ? "LONG" : "SHORT", ty == 1 ? "trend-pullback" : "balance-fade", zl, zh, b.v, avg, delta, (int)div);
                break;
            }
        }
    }
    void az_try_enter(int dir, const AzArm& a, const Bar& b, int hhmm, double vw, double sd) {
        const char* side = dir > 0 ? "LONG" : "SHORT";
        auto skip = [&](const char* why) {
            LOG("[TREND absorption_zone] setup %s %s skipped: %s (zone=[%.2f,%.2f] daytype=%d votes=[%s])",
                side, a.type == 1 ? "trend" : "balance", why, a.zl, a.zh, az_daytype_, az_votes_str_.c_str());
        };
        if (!in_hhmm(hhmm, tc_.az_from, tc_.az_to)) { skip("outside_entry_window"); return; }
        if (!can_enter(hhmm, dir)) { skip("cannot_enter"); return; }
        if (az_day_R_ <= tc_.az_max_loss_R) { skip("max_daily_loss_R"); return; }
        if (tc_.az_ema200_bias && ((dir > 0 && b.c <= az_ema200_) || (dir < 0 && b.c >= az_ema200_))) { skip("ema200_bias"); return; }
        if (a.type == 1 && tc_.az_require_slope) {
            const double sl = az_slope(); if ((dir > 0 && sl <= 0) || (dir < 0 && sl >= 0)) { skip("vwap_slope"); return; }
        }
        if (tc_.az_require_div && !a.div) { skip("no_divergence"); return; }
        const int lv = az_levels_near(a.zl, a.zh, tc_.az_tol * atr_);
        if (lv < tc_.az_min_levels) { skip("levels"); return; }
        // re-entry / dead zone (same zone = overlapping range, same direction)
        for (auto& z : az_zones_) {
            const bool same = z.dir == dir && !(a.zh < z.zl || a.zl > z.zh);
            if (!same) continue;
            if (z.stops >= 2) { skip("zone_dead"); return; }
            if (z.stops == 1 && (!tc_.az_allow_reentry || a.vol <= z.vol)) { skip("reentry_not_allowed"); return; }
        }
        const double entry = b.c;
        const double stop = dir > 0 ? a.ext - tc_.az_stop_ticks * kAzTick : a.ext + tc_.az_stop_ticks * kAzTick;
        const double risk = (entry - stop) * dir;
        if (risk <= 0) { skip("bad_stop"); return; }
        double t1, t2;
        if (a.type == 1) { t1 = dir > 0 ? vw + sd : vw - sd; t2 = dir > 0 ? day_hi_ : day_lo_; }
        else             { t1 = vw;                           t2 = dir > 0 ? vw + sd : vw - sd; }
        if ((t2 - t1) * dir <= 0) t2 = t1;
        if ((t1 - entry) * dir < tc_.az_min_rr * risk) { skip("target_too_close"); return; }
        az_pos_dir_ = dir; az_type_ = a.type; az_entry_ = entry; az_stop_ = stop; az_risk_ = risk;
        az_t1_ = t1; az_t2_ = t2; az_t1_hit_ = false; az_exit_sent_ = false; az_zl_ = a.zl; az_zh_ = a.zh; az_vol_ = a.vol;
        LOG("[TREND absorption_zone] ENTRY %s %s entry=%.2f stop=%.2f (1R=%.2f) t1=%.2f t2=%.2f exit=%s daytype=%d votes=[%s] levels=%d div=%d",
            side, a.type == 1 ? "trend-pullback" : "balance-fade", entry, stop, risk, t1, t2, tc_.az_exit.c_str(),
            az_daytype_, az_votes_str_.c_str(), lv, (int)a.div);
        emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, a.type == 1 ? "az_trend_pullback" : "az_balance_fade");
    }
    void az_exit(const char* why, double px) {
        az_exit_sent_ = true; az_exit_px_ = px; az_exit_why_ = why;
        emit(OrbSignal::FLATTEN_EOD, px, why);
    }
    void az_check_exit(double px) {
        const int d = az_pos_dir_;
        if ((px - az_stop_) * d <= 0) { az_exit(az_t1_hit_ ? "az_breakeven" : "az_stop", px); return; }
        const bool hit1 = (px - az_t1_) * d >= 0, hit2 = (px - az_t2_) * d >= 0;
        if (tc_.az_exit == "t1" || (az_type_ == 2 && tc_.az_exit != "t2" && tc_.az_exit != "trail")) {
            if (hit1) az_exit("az_target1", px);
            return;
        }
        if (hit1 && !az_t1_hit_) {
            az_t1_hit_ = true;
            if ((az_entry_ - az_stop_) * d > 0) az_stop_ = az_entry_;   // stop to entry
            LOG("[TREND absorption_zone] target 1 %.2f reached — stop to entry %.2f", az_t1_, az_stop_);
        }
        const bool use_t2 = tc_.az_exit == "t2" || az_type_ == 2;
        if (use_t2 && az_t1_hit_ && hit2) az_exit("az_target2", px);
    }
    void az_on_closed(const std::string& reason) {
        if (az_pos_dir_ == 0) return;
        const bool executed = reason.rfind("not_executed", 0) != 0;
        if (executed) {
            const double px = az_exit_sent_ ? az_exit_px_ : last_px_;
            const double r = az_risk_ > 0 ? (px - az_entry_) * az_pos_dir_ / az_risk_ : 0.0;
            az_day_R_ += r;
            const bool stopped = r < 0;
            bool found = false;
            for (auto& z : az_zones_) if (z.dir == az_pos_dir_ && !(az_zh_ < z.zl || az_zl_ > z.zh)) { found = true; if (stopped) ++z.stops; z.vol = std::max(z.vol, az_vol_); }
            if (!found) az_zones_.push_back(AzZone{az_pos_dir_, az_zl_, az_zh_, stopped ? 1 : 0, az_vol_});
            LOG("[TREND absorption_zone] closed (%s / %s) ~%.2f R (estimated at %.2f) — day %.2f R",
                az_exit_sent_ ? az_exit_why_.c_str() : "host", reason.c_str(), r, px, az_day_R_);
        }
        az_pos_dir_ = 0; az_exit_sent_ = false; az_t1_hit_ = false;
    }


    // ══ trend_confirm (2026-10-07) ═══════════════════════════════════════════════════════════════
    double tcf_er() const {   // Kaufman efficiency ratio over tcf_er_bars tf closes
        const int N = tc_.tcf_er_bars; const size_t n = tf_.size();
        if (N <= 0 || (int)n < N + 1) return 0.0;
        double path = 0.0;
        for (size_t k = n - N; k < n; ++k) path += std::fabs(tf_[k].c - tf_[k - 1].c);
        return path > 0 ? std::fabs(tf_[n - 1].c - tf_[n - 1 - N].c) / path : 0.0;
    }
    double tcf_flow() const {   // aggressor buy share over the last tcf_flow_bars tf bars
        const int K = tc_.tcf_flow_bars; const size_t n = tf_.size();
        if (K <= 0 || (int)n < K) return 0.5;
        double v = 0, bv = 0; for (size_t k = n - K; k < n; ++k) { v += tf_[k].v; bv += tf_[k].bv; }
        return v > 0 ? bv / v : 0.5;
    }
    double tcf_slope() const {
        if (tcf_vw_hist_.size() < 7 || atr_ <= 0) return 0.0;
        return (tcf_vw_hist_.back() - tcf_vw_hist_[tcf_vw_hist_.size() - 7]) / atr_;
    }
    // Confirmation values for a trend_confirm entry in `dir` on bar `b` (session VWAP `vw`). ONE
    // computation shared by mode_tcf (the decision) and tcf_status() (the live dashboard), so the page
    // can never show a check passing that the strategy would fail.
    struct TcfConf {
        double er = 0, slope = 0, flow = 0.5, vol_ratio = 0, delta = 0, atr = 0;
        bool er_ok = true, slope_ok = true, vwap_side_ok = true, flow_ok = true, delta_ok = true, vol_ok = true, atr_ok = true;
    };
    TcfConf tcf_confirm(const Bar& b, int dir, double vw) const {
        TcfConf c;
        c.er = tcf_er(); c.slope = tcf_slope(); c.flow = tcf_flow(); c.atr = atr_;
        const double avg = avg_vol_prior(20);
        c.vol_ratio = avg > 0 ? b.v / avg : 0.0;
        c.delta = 2.0 * b.bv - b.v;
        c.er_ok = !(tc_.tcf_er_min > 0 && c.er < tc_.tcf_er_min);
        c.slope_ok = !(tc_.tcf_slope_min > 0 && (tcf_vw_hist_.size() < 7 || c.slope * dir < tc_.tcf_slope_min));
        c.vwap_side_ok = !(tc_.tcf_vwap_side && vw > 0 && (b.c - vw) * dir <= 0);
        c.flow_ok = !(tc_.tcf_flow_min > 0 && (dir > 0 ? c.flow < tc_.tcf_flow_min : c.flow > 1.0 - tc_.tcf_flow_min));
        c.delta_ok = c.delta * dir > 0;
        c.vol_ok = !(tc_.tcf_vol_mult > 0 && (avg <= 0 || c.vol_ratio < tc_.tcf_vol_mult));
        c.atr_ok = !((tc_.tcf_min_atr > 0 && atr_ < tc_.tcf_min_atr) || (tc_.tcf_max_atr > 0 && atr_ > tc_.tcf_max_atr));
        return c;
    }
    void mode_tcf(const Bar& b, int hhmm) {
        const double kf = 2.0 / (tc_.tcf_ema_fast + 1), km = 2.0 / (tc_.tcf_ema_mid + 1), ks = 2.0 / (tc_.tcf_ema_slow + 1);
        tcf_ef_ = tcf_ef_ <= 0 ? b.c : tcf_ef_ + kf * (b.c - tcf_ef_);
        tcf_em_ = tcf_em_ <= 0 ? b.c : tcf_em_ + km * (b.c - tcf_em_);
        tcf_es_ = tcf_es_ <= 0 ? b.c : tcf_es_ + ks * (b.c - tcf_es_);
        tcf_em_hist_.push_back(tcf_em_); if (tcf_em_hist_.size() > 4) tcf_em_hist_.pop_front();
        ++tcf_n_;
        // VWAP of the anchor session (TrendConfig::session: rth / globex / window) — in_rth_ means
        // "inside the anchor session" for every anchor, so this works in Asia, London or NY alike.
        const double vw = in_rth_ ? vwap() : 0.0;
        if (vw > 0) { tcf_vw_hist_.push_back(vw); if (tcf_vw_hist_.size() > 200) tcf_vw_hist_.pop_front(); }
        // trend state on this bar
        int tdir = 0;
        if (tcf_n_ >= tc_.tcf_ema_mid + 3 && tcf_em_hist_.size() >= 4) {
            const double em3 = tcf_em_hist_.front();
            if (tcf_ef_ > tcf_em_ && tcf_em_ > tcf_es_ && tcf_em_ > em3) tdir = 1;
            else if (tcf_ef_ < tcf_em_ && tcf_em_ < tcf_es_ && tcf_em_ < em3) tdir = -1;
        }
        const double tol = tc_.tcf_pb_tol_atr * atr_;
        TcfBar rec; rec.dir = tdir;
        rec.touch_long = b.l <= tcf_ef_ + tol; rec.touch_short = b.h >= tcf_ef_ - tol;
        tcf_bars_.push_back(rec); if (tcf_bars_.size() > 64) tcf_bars_.pop_front();
        // exits evaluated on the bar close: trail update, close through ema_mid
        if (sess_.in_position && tcf_dir_ != 0 && !tcf_exit_sent_) {
            const int d = tcf_dir_;
            tcf_best_ = d > 0 ? std::max(tcf_best_, b.h) : std::min(tcf_best_, b.l);
            if ((tcf_best_ - tcf_entry_) * d >= tcf_risk_) {
                const double trail = tcf_best_ - d * tc_.tcf_trail_atr * atr_;
                if ((trail - tcf_stop_) * d > 0) { tcf_stop_ = trail; tcf_trail_on_ = true; }
            }
            if (tc_.tcf_exit_ema && ((d > 0 && b.c < tcf_em_) || (d < 0 && b.c > tcf_em_))) { tcf_exit("tcf_ema_exit", b.c); return; }
        }
        if (sess_.in_position) return;
        const size_t n = tf_.size(); if (n < 3) return;
        const Bar& p = tf_[n - 2];
        const double delta = 2.0 * b.bv - b.v;
        for (int dir : {1, -1}) {
            if (tdir != dir) continue;
            // pattern: pullback or breakout
            bool pattern = false; const char* why = nullptr;
            if (tc_.tcf_entry == "breakout") {
                const int B = tc_.tcf_bo_bars;
                if ((int)n >= B + 1) {
                    double ext = dir > 0 ? std::numeric_limits<double>::lowest() : std::numeric_limits<double>::max();
                    for (size_t k = n - 1 - B; k < n - 1; ++k) ext = dir > 0 ? std::max(ext, tf_[k].h) : std::min(ext, tf_[k].l);
                    pattern = dir > 0 ? b.c > ext : b.c < ext;
                }
                why = dir > 0 ? "tcf_breakout_long" : "tcf_breakout_short";
            } else {
                bool touched = false;
                const int P = tc_.tcf_pb_bars; const size_t m = tcf_bars_.size();
                for (size_t k = (m > (size_t)P + 1 ? m - 1 - P : 0); k + 1 < m; ++k)   // bars before the trigger
                    if (tcf_bars_[k].dir == dir && (dir > 0 ? tcf_bars_[k].touch_long : tcf_bars_[k].touch_short)) touched = true;
                pattern = touched && (dir > 0 ? b.c > p.h : b.c < p.l);
                why = dir > 0 ? "tcf_pullback_long" : "tcf_pullback_short";
            }
            if (!pattern) continue;
            // confirmations (shared with tcf_status — see tcf_confirm)
            const TcfConf cf = tcf_confirm(b, dir, vw);
            const double er = cf.er, sl = cf.slope, fl = cf.flow, vr = cf.vol_ratio;
            std::string fail;
            if (!cf.er_ok) fail += "er ";
            if (!cf.slope_ok) fail += "vwap_slope ";
            if (!cf.vwap_side_ok) fail += "vwap_side ";
            if (!cf.flow_ok) fail += "flow ";
            if (!cf.delta_ok) fail += "trigger_delta ";
            if (!cf.vol_ok) fail += "volume ";
            if (tc_.tcf_min_atr > 0 && atr_ < tc_.tcf_min_atr) fail += "atr_low ";
            if (tc_.tcf_max_atr > 0 && atr_ > tc_.tcf_max_atr) fail += "atr_high ";
            if (!can_enter(hhmm, dir)) fail += "cannot_enter ";
            // stop: pullback structure -/+ 0.25 ATR, never farther than tcf_stop_atr x ATR
            const int P = std::max(1, tc_.tcf_pb_bars);
            double ext = dir > 0 ? std::numeric_limits<double>::max() : std::numeric_limits<double>::lowest();
            for (size_t k = (n > (size_t)P ? n - P : 0); k < n; ++k) ext = dir > 0 ? std::min(ext, tf_[k].l) : std::max(ext, tf_[k].h);
            double stop = ext - dir * 0.25 * atr_;
            const double cap = b.c - dir * tc_.tcf_stop_atr * atr_;
            if ((cap - stop) * dir > 0) stop = cap;
            const double risk = (b.c - stop) * dir;
            if (risk <= 0) fail += "bad_stop ";
            if (!fail.empty()) {
                LOG("[TREND trend_confirm] %s skipped: %s(er=%.2f slope=%.2f flow=%.2f vol=%.2fx delta=%.0f atr=%.2f)",
                    why, fail.c_str(), er, sl, fl, vr, delta, atr_);
                continue;
            }
            tcf_dir_ = dir; tcf_entry_ = b.c; tcf_stop_ = stop; tcf_risk_ = risk; tcf_best_ = b.c;
            tcf_target_ = tc_.tcf_target_r > 0 ? b.c + dir * tc_.tcf_target_r * risk : 0.0;
            tcf_trail_on_ = false; tcf_exit_sent_ = false;
            tcf_snap_ = tcf_status(last_ts_);
            tcf_snap_.er = cf.er; tcf_snap_.er_ok = cf.er_ok; tcf_snap_.slope = cf.slope; tcf_snap_.slope_ok = cf.slope_ok;
            tcf_snap_.vwap_side_ok = cf.vwap_side_ok; tcf_snap_.flow = cf.flow; tcf_snap_.flow_ok = cf.flow_ok;
            tcf_snap_.vol_ratio = cf.vol_ratio; tcf_snap_.vol_ok = cf.vol_ok; tcf_snap_.delta = delta; tcf_snap_.atr_ok = cf.atr_ok;
            tcf_snap_.stage = tcf_snap_.stage_flat = "signal"; tcf_snap_.bias = dir;
            tcf_snap_ok_ = true;
            LOG("[TREND trend_confirm] ENTRY %s @%.2f stop=%.2f (1R=%.2f) target=%.2f er=%.2f slope=%.2f flow=%.2f vol=%.2fx delta=%.0f "
                "atr=%.2f ema=%.2f/%.2f/%.2f vwap=%.2f", why, b.c, stop, risk, tcf_target_, er, sl, fl, vr, delta, atr_, tcf_ef_, tcf_em_, tcf_es_, vw);
            emit(dir > 0 ? OrbSignal::BUY : OrbSignal::SELL, b.c, why);
            return;
        }
    }
    void tcf_exit(const char* why, double px) {
        tcf_exit_sent_ = true;
        LOG("[TREND trend_confirm] exit %s @%.2f (entry %.2f stop %.2f, ~%.2f R)", why, px, tcf_entry_, tcf_stop_,
            tcf_risk_ > 0 ? (px - tcf_entry_) * tcf_dir_ / tcf_risk_ : 0.0);
        emit(OrbSignal::FLATTEN_EOD, px, why);
    }
    void tcf_check_exit(double px) {
        const int d = tcf_dir_;
        if ((px - tcf_stop_) * d <= 0) { tcf_exit(tcf_trail_on_ ? "tcf_trail" : "tcf_stop", px); return; }
        if (tcf_target_ > 0 && (px - tcf_target_) * d >= 0) tcf_exit("tcf_target", px);
    }

    // ── state ────────────────────────────────────────────────────────────────
    TrendConfig tc_; OrbConfig risk_; SignalCallback cb_;
    TrendSession sess_;
    double last_px_ = 0; int64_t last_ts_ = 0, entry_ts_ = 0; int pos_dir_ = 0; bool eod_emitted_ = false;
    Bar m1_{}; Bar tf_cur_{}; std::vector<Bar> tf_; std::deque<Bar> m1_hist_;
    double atr_ = 0, ema_f_ = 0, ema_s_ = 0, ema20_ = 0; std::deque<double> ema_s_prev5_; std::deque<double> vol_hist_;
    std::deque<double> os_c_;                                 // open_scalp: the last 11 tf closes
    // session context
    bool in_rth_ = false, rth_seen_ = false, have_prev_ = false;
    static constexpr int kFullRthLastMod = 15 * 60 + 30;   // a full RTH session trades at or after 15:30 ET (early closes end 13:00/13:15)
    int rth_last_mod_ = -1;
    double rth_open_ = 0, rth_close_ = 0; int rth_open_mod_ = 0;
    double day_hi_ = std::numeric_limits<double>::lowest(), day_lo_ = std::numeric_limits<double>::max();
    std::deque<Bar> f5_;   // flag5: the last 13 tf bars (overnight included)
    std::string cur_mode_, pos_mode_; double tp_r_next_ = std::nan("");   // multi: mode being run / that opened the position; next target
    bool pd_done_ = false, presence_ = false; std::deque<double> pd_c_;   // path_dir (presence_: the last entry was a presence trade)
    double on_hi_ = std::numeric_limits<double>::lowest(), on_lo_ = std::numeric_limits<double>::max();
    double prev_hi_ = 0, prev_lo_ = 0, prev_close_ = 0, prev2_lo_ = 0, prev2_close_ = 0; bool have_prev2_ = false;
    TakeSkipModel ts_;                                       // ts_model (take_skip.hpp); ok() false = no model
    double vwap_pv_ = 0, vwap_v_ = 0; std::vector<double> vwap_hist_;
    double lf_hi_ = 0, lf_lo_ = 0, lf_prev_c_ = 0; int lf_n_ = 0; bool lf_flow_seen_ = false;   // asia_sweep / round_break
    double gr_hi_ = 0, gr_lo_ = 0; int gr_n_ = 0; bool gr_done_ = false;                          // gap_or_retest
    double gb_hi_ = 0, gb_lo_ = 0; int gb_n_ = 0; bool gb_done_ = false;                          // gap_breakout (RTH bars before the bucket)
    double bdh_hi_ = 0, bdh_lo_ = 0; int bdh_n_ = 0; bool bdh_done_ = false;                      // bdh opening range
    Bar leg5_; int leg5_n_ = 0;                                                                     // 2026-11-11 legs: own 5m bars
    double mpb_pv_ = 0, mpb_v_ = 0;                                                                // mom_pullback: research VWAP ((h+l+c)/3 × v, RTH bars)
    Bar m5_; int m5_n_ = 0;                                                                         // multi: 5-minute bar for gap_or_retest
    std::deque<double> mom_c_; double mom_ema_ = 0.0, mom_h5_ = 0.0, mom_l5_ = 0.0; int mom_n5_ = 0; bool mom_halt_ = false;   // mom_dir
    std::deque<std::pair<double, double>> mom_hl_; double mom_prev5_ = 0.0, mom_vwap_prev5_ = 0.0;
    int mp_dir_ = 0, mp_orn_ = 0; double mp_orh_ = 0.0, mp_orl_ = 0.0; bool mp_gr_done_ = false;   // mom_dir: the plan's direction
    Bar bg_hist_[2]; int bg_n_ = 0; bool bg_done_ = false;                                       // box_go: the two 5-minute bars before
    int drive_x_entry_mod_ = -1; double drive_x_px_ = 0, drive_x_best_ = 0, drive_x_risk_ = 0; bool drive_x_stall_done_ = false;   // thesis exits
    int drive_dir_ = 0; bool drive_done_ = false; bool late_armed_ = false; int drive_late_i_ = 0; double gap_ = 0; bool gap_done_ = false; bool tod_done_ = false;
    // 2026-09-28 modes
    double ort_hi_ = 0, ort_lo_ = 0; bool ort_set_ = false; int ort_arm_ = 0, ort_age_ = 0; bool ort_used_long_ = false, ort_used_short_ = false;
    bool gf_done_ = false; int gf_dir_ = 0;
    double nb_hi_ = 0, nb_lo_ = 0; bool nb_set_ = false, nb_done_ = false; bool event_day_ = false, fomc_day_ = false;
    double ib_hi_ = 0, ib_lo_ = 0; bool ib_set_ = false; int ib_dir_ = 0; double ib_target_ = 0;
    bool hold_done_ = false; bool event_next_day_ = false, fomc_next_day_ = false; double prev_open_ = 0.0;
    std::deque<double> close_hist_;                          // RTH closes, newest last (hold daily-context filters)
    int hold_sessions_ = 0; bool hold_eod_checked_ = false, hold_eod_exit_ = false;   // multi-day hold bookkeeping
    double vix_level_ = 0.0, vix_chg5_ = 0.0, vix_pct_ = 0.0, vix_chg1_ = 0.0; bool vix_known_ = false;   // set_vix (prior close's regime)
    int last_units_ = 0;                                     // conviction stack of the last entry signal (0 = config qty)
    int size_mult_ = 0;                                      // conviction size multiplier of the last entry signal (0 = none)
    bool sc_done_ = false;                                   // sess_cont: today's decision taken
    double day_atr_ = 0.0; bool ab_used_long_ = false, ab_used_short_ = false;
    static constexpr int kNmMinutes = 390;                     // noise_momentum: RTH minutes 09:30–15:59
    std::vector<double> nm_today_; int nm_today_n_ = 0; std::deque<std::vector<double>> nm_hist_;
    bool lf_used_long_ = false, lf_used_short_ = false;                              // level_fade
    int vr_above_ = 0, vr_below_ = 0; bool vr_used_long_ = false, vr_used_short_ = false;   // vwap_reclaim
    double rb_hi_ = std::numeric_limits<double>::lowest(), rb_lo_ = std::numeric_limits<double>::max();   // range_break
    bool rb_built_ = false, rb_done_ = false, rb_used_long_ = false, rb_used_short_ = false;
    double rb_v_ = 0.0, rb_bv_ = 0.0;                            // window volume / aggressor-buy volume (rb_of_filter)
    double stop_dist_ = 0.0;                                     // per-trade stop distance of the last entry signal (0 = none)
    int64_t rth_open_ts_ = 0;                                     // first print of today's anchor session
    double on_open_ = 0.0;                                       // first print at/after 18:00 ET of the current session
    double stop_hint_ = 0.0;                                     // structural stop of the last entry signal (0 = none)
    double target_px_ = 0.0;                                     // absolute target of the last entry signal (0 = none) — flag_take
    // vwap_level state (see mode_vwap_level): EMAs of 1-minute closes from the open, the previous bar, level-touch memory, the
    // 10:00 path verdict, pending wick-breaks
    std::map<int, VlCell> vl_cells_;                             // slot start (minutes of day) → which gate / entries trade there
    double vl_e7_ = 0.0, vl_e9_ = 0.0, vl_e7p_ = 0.0, vl_e9p_ = 0.0; bool vl_ema_init_ = false;
    double vl_prev_c_ = 0.0, vl_prev_vw_ = 0.0, vl_prev_sd_ = 0.0; int vl_idx_ = 0; int vl_last_at_[3] = {0, 0, 0};
    int vl_pgap_ = 0; bool vl_path_done_ = false; double vl_or_hi_ = 0.0, vl_or_lo_ = 0.0;
    std::vector<VlPending> vl_pend_;
    // flag_take state (RTH 1-minute bars from 09:30, the ft_tf chart on the 09:30 grid, the flag being followed)
    struct FtBar { double o = 0, h = 0, l = 0, c = 0, v = 0; int m0 = 0; double bv = 0; };   // bv = aggressor-buy volume
    std::vector<FtBar> ft_m1_, ft_bars_;
    double ft_pv_ = 0, ft_vv_ = 0, ft_hi_ = 0, ft_lo_ = 0, ft_or_h_ = 0, ft_or_l_ = 0, ft_lod_ = 0;
    double ft_pv2_ = 0; std::deque<double> ft_vw_hist_;   // Σ tp²·v and the per-minute VWAP (ft_vwap_slope_sd)
    int ft_lod_bar_ = 0; std::vector<int> ft_reg_;
    std::vector<WfChart> wf_charts_; double wf_so_ = 0, wf_hi_ = -1e18, wf_lo_ = 1e18, wf_pv_ = 0, wf_vv_ = 0, wf_day_pnl_ = 0;
    int wf_last_mm_ = -1; bool wf_green_ = false; WfFeat wf_cur_, wf_last_feat_;
    int gr_tr_dir_ = 0; double gr_tr_ent_ = 0, gr_tr_R_ = 0, gr_tr_best_ = 0, gr_tr_stop_ = 0; bool gr_tr_armed_ = false;   // gr_trail_r state
    int wf_tr_dir_ = 0; double wf_tr_ent_ = 0, wf_tr_R_ = 0, wf_tr_best_ = 0, wf_tr_stop_ = 0;   // wf_trail_r state of the open position
    double wf_pass_pnl_ = 0.0; int wf_skips_ = 0;   // closed profit of the evaluation (never reset by a session) · flags skipped today for a wide stop
    std::deque<std::pair<int64_t, double>> wf_m1c_; std::map<int64_t, double> wf_strmin_; time_t wf_strmin_sig_ = 0; bool wf_strmin_loaded_ = false;   // wf_straight_file
    std::map<int64_t, std::pair<double, double>> wf_ahead_; time_t wf_ahead_sig_ = 0; bool wf_ahead_loaded_ = false; int64_t wf_ahead_warn_ = -1;   // wf_ahead_file
    std::map<int64_t, double> wf_gapmax_; int wf_gapmax_day_ = -1; time_t wf_gapmax_sig_ = 0; bool wf_gapmax_loaded_ = false;   // wf_gap_max_file
    std::vector<int64_t> wf_news_; int wf_news_day_ = -1; std::vector<time_t> wf_news_sig_; bool wf_news_loaded_ = false; int64_t rth_last_day_ = 0, prev_day_ = 0;   // wf_skip_news
    bool ft_follow_ = false, ft_armed_ = false, ft_lh_ = false;  // following a registered flag (busy) / a TAKE flag waiting for its entry
    double ft_H_ = 0, ft_M_ = 0, ft_flo_ = 0, ft_hbl_ = 0, ft_p2h_ = 0, ft_b2h_ = 0; int ft_nb_ = 0, ft_nb2_ = 0; bool ft_p2_ok_ = false, ft_arm2_ = true;
    std::map<int, double> vp_cur_; double vp_poc_ = 0, vp_vah_ = 0, vp_val_ = 0; bool vp_ready_ = false; bool vp_used_long_ = false, vp_used_short_ = false; int vp_dir_ = 0;
    int squeeze_count_ = 0; int st_dir_ = 0; double st_up_ = 0, st_dn_ = 0; int reenter_dir_ = 0;
    std::deque<double> ref_closes_;
    // families added 2026-09-21
    int td_dir_ = 0; bool td_done_ = false; int vwap_side_ok_ = 0, vwap_side_n_ = 0;
    int fb_dir_ = 0, fb_age_ = 0; double fb_level_ = 0;
    double cum_delta_ = 0, cum_vol_ = 0; std::deque<double> delta_hist_;
    double htf_ema_ = 0, htf_close_ = 0; int htf_n_ = 0;
    double best_px_ = 0;
    bool was_in_window_ = false;
    double q_bid_ = 0, q_ask_ = 0; int q_bsz_ = 0, q_asz_ = 0; int64_t q_ts_ = 0;   // latest quote
    int imb_dir_ = 0; int64_t imb_since_ = 0;                                          // book_imbalance state
    double ema_rf_ = 0, ema_rm_ = 0, ema_rs_ = 0;                                       // ema_ribbon
    double thrust_entry_ref_ = 0;                                                      // thrust_fade
    int abs_dir_ = 0, abs_age_ = 0; double abs_mid_ = 0.0;                              // absorption_reversal (armed fade)
    std::deque<double> bar_delta_hist_;                                                // per tf bar: 2·bv − v
    // absorption_zone
    double vwap_pv2_ = 0;                                                              // Σ p²·v for the VWAP SD bands
    AzArm az_arm_[2];
    std::vector<AzZone> az_zones_;
    std::deque<double> az_vw_tf_, az_closes_, az_cd_tf_;
    int64_t az_bar_idx_ = 0;
    double az_or_hi_ = std::numeric_limits<double>::lowest(), az_or_lo_ = std::numeric_limits<double>::max();
    bool az_or_done_ = false; int az_or_break_dir_ = 0; bool az_touch_vwap_since_break_ = false;
    int az_last_close_side_ = 0, az_vwap_crosses_ = 0; double az_cd_peak_ = 0; int az_cd_last_sign_ = 0, az_cd_flips_ = 0;
    int az_daytype_ = 0, az_daytype_dir_ = 0; bool az_c30_ = false, az_c60_ = false; std::string az_votes_str_ = "-";
    double az_ema200_ = 0, az_day_R_ = 0;
    int az_pos_dir_ = 0, az_type_ = 0; double az_entry_ = 0, az_stop_ = 0, az_risk_ = 0, az_t1_ = 0, az_t2_ = 0;
    bool az_t1_hit_ = false, az_exit_sent_ = false; double az_exit_px_ = 0; std::string az_exit_why_;
    double az_zl_ = 0, az_zh_ = 0, az_vol_ = 0;
    int64_t az_week_ = -1; double az_wk_pv_ = 0, az_wk_v_ = 0, az_pdh_pv_ = 0, az_pdh_v_ = 0, az_pdl_pv_ = 0, az_pdl_v_ = 0;
    double az_cur_hi_ = std::numeric_limits<double>::lowest(), az_cur_lo_ = std::numeric_limits<double>::max();
    double az_cur_hi_pv_ = 0, az_cur_hi_v_ = 0, az_cur_lo_pv_ = 0, az_cur_lo_v_ = 0;
    // trend_confirm
    struct TcfBar { int dir = 0; bool touch_long = false, touch_short = false; };
    TcfStatus tcf_snap_{}; bool tcf_snap_ok_ = false;   // entry-decision snapshot (tcf_entry_snapshot)
    std::deque<TcfBar> tcf_bars_;
    std::deque<double> tcf_em_hist_, tcf_vw_hist_;
    double tcf_ef_ = 0, tcf_em_ = 0, tcf_es_ = 0; int64_t tcf_n_ = 0;
    int tcf_dir_ = 0; double tcf_entry_ = 0, tcf_stop_ = 0, tcf_risk_ = 0, tcf_best_ = 0, tcf_target_ = 0;
    bool tcf_trail_on_ = false, tcf_exit_sent_ = false;
};
