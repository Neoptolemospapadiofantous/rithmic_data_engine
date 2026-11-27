# Volume at the small-box breakout (pre-registered 2026-11-20, before the run)

Founder, after 2026-11-20_small_boxes.md: "on trades we should be taking is there anything we should be expecting on the book for
the breakout" → "or volume". Book: not run here (order-by-order data 2023-03 → 2026-03 only, ~430 trades). Volume: the 1-minute
cache has it for the whole history. Already closed and NOT re-run: volume gates on flags (2026-11-08_flagimp_volume,
2026-11-09_flag_volume_rtrail), volume skip rules on the two hand trades (2026-11-19_volume_patterns_hand). New here: volume AT a
box break. Every number below is ours.

Program research/programs/small_box_volume.py → out/small_box_volume.txt. Read-only. Same cache, boxes (S = 0.10 ATR14 for 10+ min,
M = 0.20 for 20+ min), CONTEXT, bracket, cost ($5 = 0.25 pt), entry window and one-position-at-a-time rule as
2026-11-20_small_boxes.md. Population = T1, the break taken WITH THE DAY (both sides; long-only printed).

## Reads (all known at the close of the break bar)
- V1 BREAK-BAR VOLUME: volume of the break bar ÷ mean 1-minute volume of the box's bars ≥ 1.5.
- V2 DRY-UP: mean volume of the second half of the box ÷ the first half ≤ 0.8.
- V3 BOTH: V1 and V2.
Each read is its own cell (only breaks with the read are taken) and has its COMPLEMENT cell (only breaks without it).

## Cells: 3 reads × 2 sizes = 6 verdict looks (≈ 0.2 false PASS by chance)
## Pass
Net R per trade > 0 in 2010-19, 2020-24 AND 2025-26, t ≥ 2 on 2020-26, ≥ 20 trades a year in every period, above its COMPLEMENT on
2020-26 AND above the CONTEXT TWIN on 2020-26 (the random minute with the same day reads — the bar T1 itself failed).
Printed without a verdict: the same split on every break (no day filter). A PASS is a candidate for a forward record, not a rule.
No other thresholds or volume reads after this run.

## Results
### Run 2026-11-20 (out/small_box_volume.txt)
**3 of 6 cells pass** (≈ 0.2 expected by chance). Net R per trade 2010-19 / 2020-24 / 2025-26 (t on 2020-26), break WITH THE DAY:
M box volume dried up: +0.097 / +0.178 / +0.134 (t +4.06, 91-108 a year, win 54-55 %) vs complement +0.105, twin +0.116 → PASS (long 2020-26 +0.197, short +0.066).
M both (dry-up + break bar ≥ 1.5×): +0.063 / +0.190 / +0.047 (t +3.36, 55-82 a year) → PASS. S both: +0.021 / +0.176 / +0.073 (t +2.67, 59-86 a year) → PASS.
FAIL: S break-bar volume +0.025 / +0.112 / +0.122 (below twin +0.127) · S dry-up +0.010 / +0.133 / −0.018 · M break-bar volume +0.041 / +0.131 / +0.035 (BELOW its complement +0.147 — a loud break bar is not better).
Without the day filter no volume read lifts a break above ≈ +0.05 R (M dry-up +0.007 / +0.049 / +0.021).
NOT YET TRUSTED: a dry-up inside a box can be the clock (volume falls through the morning) — the 2026-11-08 flag volume test found exactly that. Validation = 2026-11-20_small_box_validate.md.
