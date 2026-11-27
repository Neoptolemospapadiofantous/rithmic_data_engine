# 2026-11-03 — 100-hypothesis list, lane 61-90: VWAP, reversal / liquidity, continuation (NQ RTH, 1-min)

Written BEFORE any run. Founder pasted 100 NQ intraday hypotheses ("add to do and test these as well"); this lane covers
61-90. Step 1 is triage against the ledger (research/README.md, research/catalogue/, research/preregistered/, the research DB
via `scripts/edge_lab.sh list`, data/readiness/all/scorecard.csv). Only rules MATERIALLY different from a tested one get a
new spec. Read-only on market data; no build, no replay, no config/fleet change.

## Step 1 — triage (one status per hypothesis)

Edge_lab numbers below are the stored walk-forward OOS pts/trade · PF · n at edge_lab's 1.0-pt cost; "v2" = readiness v2
level from data/readiness/all/scorecard.csv or the cited pre-registration.

| # | hypothesis (short) | status | cited test(s) and verdict |
|---|---|---|---|
| 61 | first VWAP pullback after a 0.5 % move, bounce bar, target prior extreme | ALREADY TESTED | `pc_vwap_first` (≥ 0.3/0.5 ATR away ≈ 0.4-0.6 %, first touch + close back, 2026-11-02_paste_continuation) NOT READY, +1.9 pts, t 0.76, controls 55 %; `2026-11-03_smb_vwap_pullback` incl. HOD target: 0/8 + WF amendment FAIL; `dir_vwap_pb`/`gap_vwap_pb`/`td_vwap_pb` FAIL controls |
| 62 | VWAP cross confirmed by 5 consecutive 1-min closes | TESTABLE NOW → `h100_62_vwap_cross5` | nearest: `vwap_reclaim` (30 min below, 5m close above) FAIL screen −0.52; `ema9_vwap_first_*` FAIL v2. The 5-bar 1-min confirmation is a different trigger |
| 63 | ±1 SD fade on range days | ALREADY TESTED | `2026-11-02_vwap_sd_1to1` F1f (flat VWAP) −1.2…−1.5 pts all eras, t −4.6; `rd_vwap` (realised range day, ±1.5 SD) FAIL WF −2.78; `nd_vwap` FAIL screen; `pr_vwbounce_bal` FAIL; `qm_band_fade`, `ce_band_fade` NOT READY; quiet-day MR + scale-in (2026-11-02_blindspot_quiet_mr_scale) FAIL |
| 64 | ±2 SD fade, any day | ALREADY TESTED | vwap_sd_1to1 F2 t −7.9; `vwap_fade` FAIL WF; `hw_fade_band_*` all FAIL screen; `vwbbox_sweep_price` FAIL screen −5.30; 2026-11-03_vwap_sd_vp 72 cells all negative after cost |
| 65 | ±2 SD breakout on trend days | ALREADY TESTED | `vwap_follow` (band break follow) FAIL controls +1.72; `vwbbox_break_price` (±2 SD break & hold) FAIL screen; vwap_sd_1to1 T2s (strong slope) t −5.0 |
| 66 | longs only when 30-min VWAP slope > 0 | ALREADY TESTED (as a filter) | `vwd_*` overlays (2026-10-31): gap_or_retest +8.45 vs complement +3.67 (FAIL ctrl); pdm_gap +10.96 vs +0.31; flag5 `fr_vwd` +9.31 (v2 READY, holdout 29, PF 1.45) vs `_not` +6.02 FAIL ctrl; orbx15_gap no difference (+6.25 vs +7.17). A filter, not a strategy |
| 67 | anchored VWAP from overnight low/high as a trend-day trail | NEEDS DSL | edge_lab's `vwap` is RTH-anchored (session-anchored before 09:30); no anchor-at-arbitrary-bar VWAP and no VWAP trailing exit (exits module has RTH-VWAP exits only) |
| 68 | anchored VWAP from prior day's high/low as reaction levels | NEEDS DSL | needs a multi-day anchored VWAP from the bar of yesterday's extreme. The levels themselves (PDH/PDL) are tested: `pdbox_*`, `pr_fbo_lvl`, `hw_fade_pd_*`, all FAIL |
| 69 | first-hour time on one side of VWAP predicts the close side | DESCRIPTIVE → `research/programs/h100_vwap_acceptance.py` | distance version exists (behavior_sessions NY: at 1 h ≥ 0.25 ATR from VWAP → 65 % close same side); time-share version is new |
| 70 | VWAP distance > 0.4 % AND RSI(14, 5m) beyond 70/30 → fade | TESTABLE NOW → `h100_70_vwap_rsi_fade` | stretch fades (`all_vwap`, `vwap_fade`, `highvix_vwap_fade`, `w2_vwap_lowvol`) all FAIL; the RSI(14,5m) confirmation is not tested |
| 71 | double top/bottom within 10 pts, 5m, break of the middle swing | ALREADY TESTED | `pr_dbl_hl` (eqlo/eqhi pool + higher-low + break, 2026-11-02) NOT READY +0.7, t 0.8; `pat_double` FAIL controls; `pat_double_casc` edge_lab PASS +3.15 but v2 NOT READY (R2/R4/R5 fail), holdout 218 PF 1.29 |
| 72 | three-bar reversal at the overnight high/low | ALREADY TESTED | `pc_3bar_lvl` (onh/onl among its levels) NOT READY +1.0, t 1.65; `pat_3bar` edge_lab PASS +2.51 but v2 NOT READY (t −0.15); ON-extreme sweeps `cond_rev_*`, `onbox_sweep_price` FAIL |
| 73 | pin bar at a session level, entry on the next bar's break of the pin | TESTABLE NOW → `h100_73_pin_break` | `pc_pin_lvl` (same pin + level set, entry at next open) FAIL screen; `pat_pin` FAIL screen. The stop-entry trigger (break of the pin's extreme) is new |
| 74 | engulfing bar at a session level | ALREADY TESTED | `pc_engulf_lvl` FAIL screen −4.2, t −1.79; `pat_engulf*` FAIL |
| 75 | climactic bar (> 2× 20-bar ATR) then inside bar, fade the break | ALREADY TESTED | `pr_climax_ib` (2.5×, tf 5/15) −5.2 pts, 13/yr, t −0.4; 2× vs 2.5× is a threshold, not a new rule |
| 76 | equal highs/lows (3 pts) swept, reversal on reclaim | ALREADY TESTED | `eqbox_sweep_price` FAIL screen −4.81; `sw_conf_*` (11 confluence ids) all NOT READY; `asiabox/ldnbox/onbox/pdbox_sweep_*` FAIL |
| 77 | failed breakout of PDH, short the first close back below | ALREADY TESTED | `pr_fbo_lvl` (held ≤ 2 closes, then back inside) NOT READY +0.2, holdout −0.04 R; `pdbox_sweep_price` FAIL screen −2.07; `hw_fade_pd_*` all FAIL screen |
| 78 | failed breakdown of PDL, long the first close back above | ALREADY TESTED | same ids as 77 (both sides in every spec) |
| 79 | 5m FVG, entry at 50 % of the gap, stop beyond the gap | TESTABLE NOW → `h100_79_fvg_ce` | `smc_fvg_fill` (close back above the gap top) FAIL screen; `smc_fvg_fill_lux` FAIL WF; `smc_fvg_dp` FAIL controls; `wi_silver_bullet` (anywhere inside the gap) FAIL screen. The 50 % (consequent-encroachment) touch entry is new |
| 80 | same, displacement bar volume > 120 % of 20-bar average | TESTABLE NOW → `h100_80_fvg_ce_vol` | no FVG test used the displacement bar's volume |
| 81 | RSI(14) divergence on 5m at a new session high/low | TESTABLE NOW → `h100_81_rsi_div` | `m4_cvd_div` (delta divergence, 2023+) FAIL all; RSI divergence not tested |
| 82 | inside day → next day's extreme: breakout vs fade | TESTABLE NOW (day flag via data dir) → `h100_82_id_break`, `h100_82_id_fade` + all-day twins `h100_82_all_break`, `h100_82_all_fade` | DSL has no ph2/pl2. Workaround: a scratch data dir that symlinks the cache and replaces `events.csv` so `earn` = "the prior session was an inside day". Related: `wi_crabel_nr` (narrow prior day ≠ inside day) v2 READY, `compression_breakout` FAIL controls |
| 83 | bull/bear flag: ≥ 0.3 % impulse ≤ 10 bars, ≤ 50 % retrace, break | ALREADY TESTED | `flag5_trend` (5m impulse ≥ 0.1-0.3 ATR over 6 bars, flag ≤ 60 % of it, with the day): edge_lab PASS +7.48, PF 1.53, v2 RESEARCH-READY, holdout 44 trades PF 0.83 −0.07 R; `fc5_*` PASS; `fc2_*`, `flag1m_*`, `pat_flag` FAIL. The one family in this lane that passes |
| 84 | 15m inside bar, break in the prior bar's direction | ALREADY TESTED | `pc_ib15` (after a leg) NOT READY −11.0; `pat_inside` (15m) FAIL screen; `pat_inside_casc` FAIL controls |
| 85 | higher-low trailing in an uptrend | ALREADY TESTED | `pc_hl_trail` (HH+HL, stop at swing low, trail) NOT READY −1.0, holdout t −2.2; `pat_structure*` FAIL |
| 86 | 20-EMA pullback on 5m on trend days | ALREADY TESTED | `trend_day_pb` FAIL controls +1.98; `dir_ema_pb` FAIL controls; `gap_ema_pb` FAIL screen; `m2_20gapbar` FAIL robustness; `gx_ema_*` FAIL |
| 87 | break of a 3-bar consolidation after a VWAP cross | TESTABLE NOW → `h100_87_vwapx_box` | `zfl_*` (VWAP zone + EMA + 1-min flag) FAIL screen, `trend_box2` FAIL controls — neither is "cross, then 3-bar box, then break" |
| 88 | NR7 breakout next day | TESTABLE NOW (day flag via data dir) → `h100_88_nr7_break` | `wi_crabel_nr` uses prior range < k × ATR14 (v2 READY, the known morning-move family); NR7 (smallest of the last 7 RTH ranges) not tested |
| 89 | 10:30 in the top 20 % of the day's range → long to close | TESTABLE NOW → `h100_89_top20_1030` | closest: the cascade 10:30 re-check (`so_cascade`, move from the open > k ATR), `midday_break` FAIL controls. Range-position trigger is different |
| 90 | add to winner on the second higher low vs single entry | ALREADY TESTED (pyramiding) + NEEDS DSL (exact trigger) | `cascade_pyramid` (add at +1R) FAIL controls, +4.62 vs single +4.80; `m6_gr_pyr` (add at +0.5R) NOT READY. edge_lab supports `add_r` (add at +x R) only; a structure-triggered add (second higher low) is not expressible |

## Step 2 — new specs (all `"to": "2024-12-31"`, NQ with ES confirmation, `!rollwin`, flat 15:55, one position at a time)

Long rule shown; shorts mirrored. Decision bar sees only completed bars, fill at the next bar's open (edge_lab rules).

| id | rule | grid | n |
|---|---|---|---|
| `h100_62_vwap_cross5` | scan 1m 09:45-15:00, ≤ 2/day: bar 6 closed below VWAP, bars 5…1 each closed above VWAP (VWAP as of each bar's close) → long | stopk {0.15, 0.25} ATR × rr {1.5, 2} | 4 |
| `h100_70_vwap_rsi_fade` | scan 5m 10:00-15:00, 1/day: px > VWAP × 1.004 and RSI(14) of 5m closes > 70 → short (mirror < 30 below) | stopk {0.2, 0.3} × rr {1, 2} | 4 |
| `h100_73_pin_break` | `pc_pin_lvl`'s pin + level + trend condition on the last completed 5m bar; then a completed 1-min bar trades above the pin's high (within the next 5m bar) → long; pc_pin_lvl's stop (2-bar low − 0.25, ≥ 0.05 ATR), 1.5R, scan 1m 09:50-14:35, ≤ 2/day | tr {0, 1} | 2 |
| `h100_79_fvg_ce` | scan 1m 09:45-14:30, ≤ 2/day: most recent unfilled bullish 5m FVG (unchanged over the last minute), the previous 1-min low above its 50 % line and the last 1-min low at/below it, close above the gap bottom → long; stop gap bottom − 0.25 (≥ 0.05 ATR) | fresh {0 any, 1 gap created in the last 15 min} × rr {1, 2} | 4 |
| `h100_80_fvg_ce_vol` | as 79 but the gap was made by the last completed 5m bar (geometry hi(5,3) < lo(5,1)), so the 50 % touch is within 5 min; displacement bar (5m bar 2) volume ≥ v × mean of the 20 bars before it | v {0 (no filter, the twin), 1.2} × rr {1, 2} | 4 |
| `h100_81_rsi_div` | scan 5m 10:30-15:00, 1/day: last 5m bar made a new RTH low, ≥ 0.02 ATR below the low of L min ago; the bar L min ago was itself at the then-low; RSI(14,5m) now > RSI L min ago; RTH range ≥ 0.4 ATR → long; stop below the low + 0.05 ATR (≥ 0.1 ATR) | L {30, 60} × rr {0 = hold to 15:55, 2} | 4 |
| `h100_82_id_break` | prior session inside day (RTH high < the session before's, low > it); first 5m close above ph with no RTH trade above ph before that bar → long | stopk {0.25, 0.35} × rr {0, 2} | 4 |
| `h100_82_id_fade` | inside-day flag; first 5m bar that trades above ph and closes back below it (no earlier trade above ph) → short; stop bar high + 0.25 (≥ 0.1 ATR) | rr {1, 2} | 2 |
| `h100_82_all_break`, `h100_82_all_fade` | the same two rules on every day (twins: does the inside-day flag add anything?) | as above | 6 |
| `h100_87_vwapx_box` | scan 5m 10:00-15:00, ≤ 2/day: bar 6 closed below VWAP, bar 5 closed above, bars 4-2 a box of range ≤ w ATR with bar 2 closing above VWAP, bar 1 closes above the box high → long; stop box low − 0.25 (≥ 0.05 ATR) | w {0.1, 0.2} × rr {1.5, 2} | 4 |
| `h100_88_nr7_break` | prior session's RTH range smallest of its last 7; same first-close-beyond-ph/pl rule as 82_break | stopk {0.25, 0.35} × rr {0, 2} | 4 |
| `h100_89_top20_1030` | check 10:30: px in the top 20 % of the RTH range so far and range ≥ r ATR → long, hold to 15:55 (mirror bottom 20 % short) | r {0.3, 0.5} × stopk {0.3, 0.5} | 4 |

13 ids, 50 variants. Day flags for 82 / 88 are built by `research/programs/h100_dayflags.py` from data/edge_lab/cache/NQ.csv
(RTH 09:30-15:59 bars; a session is flagged only when the two/seven prior sessions are consecutive in the data) into scratch data
dirs that symlink every other cache file. Limitation stated now: the ES confirmation run in those dirs uses the NQ day flag.

Descriptive 69: for each RTH session, share of 1-min closes 09:30-10:29 above RTH VWAP → bucket (0-20 / 20-40 / 40-60 / 60-80 /
80-100 %); report P(15:59 close above VWAP) and P(15:59 close above the 10:30 price) per bucket, 2010-24 and 2025+ separately,
next to the base rate of "VWAP side at 10:30". No trade rule, no pass bar.

## Pass rule (unchanged edge_lab gates)
why → screen → walk-forward → controls → robustness → prop fit, as in research/README.md. Run with
`EDGE_LAB_BIN=build-exp/edge_lab scripts/edge_lab.sh run … --threads 3`. A PASS gets one look at 2025-01 → 2026-10 (copy of the
spec without `to`), and a cost note: edge_lab charges 1.0 pt; live is ~1.5 pt, so a PASS whose OOS pts/trade is < +0.5 above
break-even, or whose cost × 1.5 robustness check fails, is flagged "survives only at 1.0". No re-tuning after the run.

## Result (2026-11-03, run once as registered; `build-exp/edge_lab`, `--threads 3`; nothing re-tuned)

Walk-forward = edge_lab OOS (each month the variant best over the previous 12), 2010-07 → 2024-12, at edge_lab's 1.0-pt cost;
subtract 0.5 pt for the live ~1.5-pt cost. Holdout 2025-01 → 2026-10 looked at once, for the two PASSes only (copies without
`to`, `--out` in the session scratchpad, not loaded into the DB).

| id | verdict | WF pts/trade · PF · t | trades/yr | in-sample best | controls dir/time/day | holdout 2025+ |
|---|---|---|---|---|---|---|
| h100_62_vwap_cross5 | **PASS** (edge_lab) | +1.99 · 1.08 · 1.31 | 108 | +0.11, t 0.16 | 96/100/100 % | 410 tr, +0.88 pts (+0.38 at 1.5), +0.06 R, t 0.22 |
| h100_70_vwap_rsi_fade | FAIL screen | −3.10 · 0.88 | 17 | −1.97, t −2.5 (all 4 negative) | 14/5/0 % | — |
| h100_73_pin_break | FAIL screen | −1.14 · 0.91 | 41 | −1.25, t −2.5 (worse than pc_pin_lvl's next-open entry) | 48/0/0 % | — |
| h100_79_fvg_ce | FAIL screen | −0.18 · 0.98 | 50 | −0.54, t −3.4 (all 4 negative, ~6,000 trades) | 94/12/26 % | — |
| h100_80_fvg_ce_vol | FAIL screen | −0.88 · 0.87 | 42 | v=1.2: −0.89 vs no-filter twin −0.73 — volume makes it worse | 30/0/0 % | — |
| h100_81_rsi_div | FAIL screen | −5.42 · 0.66 · −2.9 | 37 | −1.22 (all negative) | 0/0/0 % | — |
| h100_82_id_break | FAIL screen (n) | −8.22 · 0.41 (25 tr) | 1.5 | 79 trades in 14.5 yr, −0.8…−3.8 | 66/0/0 % | — |
| h100_82_id_fade | FAIL screen (n) | +5.26 · 2.33 (17 tr) | 1.0 | 70 trades, −0.2 / −0.9 | 82/98/100 % | — |
| h100_82_all_break (twin) | FAIL controls | +2.79 · 1.12 · 0.84 | 27 | +3.14, t 1.37 | 86/100/100 % | — |
| h100_82_all_fade (twin) | FAIL screen | −7.39 · 0.53 | 5 | −1.31 / −2.69 | 2/0/0 % | — |
| h100_87_vwapx_box | FAIL walk-forward | +0.54 · 1.04 · 0.31 | 34 | +0.70, t 0.64 | 80/58/100 % | — |
| h100_88_nr7_break | FAIL controls | +1.49 · 1.05 · 0.11 (38 tr) | 2.3 | +3.65 on 111, t 0.78 (all-days twin +3.14) | 24/70/98 % | — |
| h100_89_top20_1030 | **PASS** (edge_lab) | +8.21 · 1.34 · 3.03 | 53 | +5.63, t 3.19 (all 4 positive) | 100/100/100 % | 72 tr (2025 only), −3.14 pts, −0.03 R, PF 0.93 |

Reading the two PASSes honestly:
- **h100_62 (VWAP cross, 5-close confirmation) is selection luck, not an edge.** No variant is positive in-sample (best +0.11,
  t 0.16); the walk-forward profit comes from switching variants (blind −1,395 pts, walk-forward +3,562) and stood aside every month
  before 2018; ES confirmation fails (−272); t 1.31 is far below the readiness bar (t ≥ 3); holdout ≈ 0 (+0.38 pts at live cost).
  It passes edge_lab's gates, would fail readiness v2 R2/R9. Not a candidate.
- **h100_89 (10:30 at the top / bottom 20 % of the range → hold to 15:55) is the known "go with the morning move" family**
  (so_cascade's 10:30 re-check, pdm_mom, wi_crabel_nr all trade the same thing). Strong in-sample (7/7 robustness, ES +1,219,
  cost × 1.5 still +6,709 pts), but the edge sits in 2017-24 (2010-18 era +1.64 pts/trade, i.e. ~+1.1 at live cost) and the one-look
  holdout is negative (−3.14 pts on 72 trades). Monthly correlation with so_cascade only 0.17, so it is a different SELECTION of
  the same bet, not a new one. Not a candidate on its own; at most a variant to compare inside the morning-move book.
- Inside day (#82) and NR7 (#88) days are too rare for edge_lab's monthly walk-forward (1-2 trades/yr after standing aside). In-sample
  the inside-day flag makes both the breakout and the fade WORSE than the all-days twins; NR7 is no better than all days. Day flags
  came from `research/programs/h100_dayflags.py` through the `earn` slot of scratch data dirs (ES confirmation used the NQ flag).

#69 (descriptive, `research/programs/out/h100_vwap_acceptance.txt`): first-hour time above VWAP carries a little information beyond
NQ's up-drift — 2010-24 close above VWAP 64.8 % when ≥ 80 % of the first hour was above (base 58.1 %), 46.5 % when ≤ 20 % (i.e. 53.5 %
close below vs 41.9 % base); the plain "side at 10:29" already gets 56.9 % same-side closes, and the time share adds ~2 points on the
long side, ~9 on the short side. Close above the 10:30 PRICE: 58.9 % vs 55.1 % base — not a tradeable direction call. Holdout 2025-26
same shape (70.9 % / 44.1 %).

Not tested: #67 and #68 (anchored VWAP from an arbitrary bar / multi-day anchor is not in the DSL); #90's exact trigger (add on the
second higher low — edge_lab can only add at +x R; pyramiding at +R already failed). Everything else in 61-90 is cited in Step 1.
