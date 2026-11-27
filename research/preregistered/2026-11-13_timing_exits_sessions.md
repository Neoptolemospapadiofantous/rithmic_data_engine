# Entry time, exits, trails, random controls, session types: the nine surviving edges (pre-registered 2026-11-13, before any run)

Founder 2026-11-13: "how can we identify the best moment on the session to execute these strategies", then "entry exit. trail",
"other randomness", "sessions categorized".

Input: edge_lab walk-forward trades (`edge_lab run --trades`, reports/<id>.wf_trades.csv) of gap_or_retest, gap_breakout,
cascade_noon, so_cascade, es_cascade, es_gap_or_retest, weak_day_long, monday_long and hold_m1_1000. Bars: data/edge_lab/cache
NQ.csv / ES.csv (1m, ET epochs). Program: research/programs/timing_exits.py → research/programs/out/timing_exits.txt.

Decision eras (in-sample): 2010-18 / 2019-22 / 2023-24. 2025-26 is printed as a look only and decides nothing.
Cost per trade = the file's own gross − net (NQ 1.0 pt, ES 0.35 pt), applied to every variant.

## A. Entry time
Net pts per trade by entry half-hour (cascades: by check). Skip rule: a half-hour bucket is dropped only if it is net < 0 in ALL
three eras with n ≥ 30 in each AND below its random twin (part C) in all three. Otherwise every bucket stays.

## B. Exits and trails (re-simulated on 1m bars from the entry bar's open, same initial stop; one trade at a time, stop first when
stop and target fall in the same bar)
V0 hold to 15:55 · V1/V2/V3 target 1R / 2R / 3R · V4/V5 time exit 60 / 120 min · V6 break-even after +1R, hold ·
V7/V8/V9 chandelier trail 0.25 / 0.5 / 1.0 ATR from the best price (prior bars only) · V10 trail 1R after +1R.
Baseline = the same re-simulator running the spec's own exit (checked against the file's gross).
R = the spec's stop; for no-stop specs (weak_day_long) R = 0.25 ATR, no initial stop.
Adopt rule: a variant replaces the spec's exit only if (1) net per trade beats the baseline in all three eras AND (2) its edge over
its own random twin beats the baseline's edge over its twin in all three eras. Eleven variants × nine edges = 99 looks; expect a few
passes on (1) alone by chance — (2) is the guard.

## C. Randomness
Twin = the same trade on 3 other trading days within ±40 sessions (never the same day: a same-day twin is look-ahead), same clock
time, same direction, stop in the same ATR multiple, same exit. Edge = real − twin. Also printed: share of twin draws the real
mean beats over 200 bootstrap resamples of the twins.

## D. Sessions categorized
Known at the open (can be traded): gap / ATR terciles (cuts from 2010-18), prior VIX close < 15 / 15-20 / ≥ 20, prior session
type (trend: |close − open| ≥ 0.6 range; range: ≤ 0.3; else normal), ATR14 rising / falling vs 20 sessions ago, weekday.
Known only after the close (descriptive, NEVER a rule): today's type trend / normal / range, today's range vs ATR terciles.
Skip rule for a known-at-open category: net < 0 in all three eras with n ≥ 30 each. Anything else is information only.

Nothing goes live from this file; a pass becomes a spec change that must re-run edge_lab, then the holdout once.

## Result 2026-11-13 (after the run; rules unchanged) — research/programs/out/timing_exits.txt
Re-simulator reproduces every file trade exactly (median error 0.00 pts, 100 % within 0.5).
- A. Entry time: no half-hour bucket meets the skip rule on any edge (none is negative in all three eras). Read-only patterns: the
  gap retest / gap breakout earn most on 09:30-10:30 entries; the cascades' 11:00 check is negative in 2019-22 and 2023-24 but
  positive in 2010-18 (no skip); the 11:30 check is the strongest per trade but small.
- B/C. Exits: 1 of 99 meets the adopt rule — gap_or_retest V3 (3R target instead of 2R): +0.82 / +17.48 / +19.75 vs +0.42 / +16.11 /
  +16.89, edge over twins +1.71 / +14.05 / +18.88 vs +1.69 / +13.60 / +15.45. Several others beat the base on net in all eras
  ("(1)": gap_breakout 3R and 1.0 ATR trail, cascade_noon 3R and 0.5 ATR trail, so_cascade 1.0 ATR trail, es_gap_or_retest 3R) but
  not on edge over their twins — they would improve random trades the same way. Time exits, 1R targets and tight (0.25 ATR) trails
  are worse everywhere.
- D. Sessions: no known-at-open category meets the skip rule. After the close, every momentum edge is a TREND-DAY edge: trend days
  +13 to +90 pts/trade, range days −11 to −65, normal ≈ 0 or negative, in every era; same for range ≥ 1.2 ATR vs < 0.8 ATR. The
  known-at-open variables (prior VIX, prior day type, gap size, ATR trend, weekday) do not separate them consistently.
  Gap with the trade beats gap against on the cascades in all eras — already the tested cascade_gap_agree spec.
- Step for the one pass: research/ideas/gap_or_retest_3r.json edge_lab in-sample PASS (+9.75 pts/trade, PF 1.47, eras +1.41 /
  +17.35 / +17.74, controls 100 %) vs gap_or_retest +9.03 / PF 1.43. ONE holdout look 2025-01-01 → 2026-11-05 (--quick):
  3R blind-variant total +1,059 pts vs 2R +587; walk-forward (24 trades, 2026 only) +14.93 vs +3.84 pts/trade. Holdout rule met
  (net > 0 and above the base) → PAPER CANDIDATE, small sample (t ≈ 1 on the holdout). 100 looks in total today.
