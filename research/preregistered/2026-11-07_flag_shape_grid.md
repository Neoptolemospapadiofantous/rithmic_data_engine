# 2026-11-07 — Wick-flag SHAPE grid search (written before the run)

Founder: "now that we have the shape we are looking for to identify. can we do a grid search." The arm-D wick flag's shape
thresholds (src/execution/trend_strategy.hpp `wf_scan`) were picked once and never swept as a grid: pole ≥ 4 × the average bar,
pole 4-16 bars, ≥ 60 % of the pole's bars with the move, flag 2-12 bars, pullback 15-50 % of the pole, flag range ≤ 0.5 × pole,
wick ≥ 0.5 of its candle, close in the trade-side half, straightness ≥ 0.55. This sweeps them.

## Method
New TrendConfig knobs (defaults = today's hard-coded values, so the base replay is byte-identical — verified before the grid):
wf_pole_x (4), wf_pole_up (0.6), wf_pull_lo (0.15), wf_pull_hi (0.50), wf_flag_range (0.5), wf_wick (0.5), wf_pos (0.5),
wf_straight (0.55), wf_pole_bars (15 = pole start ≤ 15 bars back), wf_flag_bars (12).
Replay = research/programs/wick_flag_replay.cpp on the arm-D config (gap side, stop once green, ≤ 5, 09:45-11:00, measured
move) over data/edge_lab/cache NQ 2010-07 → today; ES the same on its cache, base and any PASS cell only.

## The grid (fixed now, before any run)
One knob at a time around the base (the rest at base):
- wf_pole_x:        3, 5, 6            (base 4)
- wf_pole_up:       0.5, 0.7           (base 0.6)
- wf_pull band:     0.10-0.40, 0.20-0.50, 0.20-0.60, 0.15-0.65   (base 0.15-0.50)
- wf_flag_range:    0.35, 0.65         (base 0.50)
- wf_wick:          0.4, 0.6           (base 0.5)
- wf_pos:           0.6                (base 0.5)
- wf_straight:      0.45, 0.65         (base 0.55)
- wf_pole_bars:     10                 (base 15)
- wf_flag_bars:     8                  (base 12)
Then a small interaction grid on the two most promising single knobs IF any single knob passes (cells fixed then, in the
results section, before that run). 17 cells + the base.

## Judging (fixed now)
Per cell vs base: net R per SESSION (a session without the cell's trades = 0) at today's cost-to-range (flag_pbo formula,
ATR 479 NQ), eras 2010-18 (reference only), 2019-22, 2023-26. PASS = per-session R higher than base in BOTH 2019-22 AND
2023-26 AND paired-session bootstrap (5000 draws, seed 20261107) p ≤ 0.05 with BH-FDR q 0.05 across the 17 cells AND ES not
worse than its base in 2019-26. Looser cells trade more: also report trades/day and skip any cell whose 2019-26 trade count
is < 60 % of base (a "pass" that is just fewer, luckier trades is not a shape improvement). Tighter cells: ≥ 25 trades per
era or "too small to conclude". A PASS becomes a forward paper variant only; nothing changes in arm D without the founder.

## Results
(appended after the run)
Run 2026-11-07 (TrendStrategy shape knobs added, defaults byte-identical to the pre-change replay — verified against
out/flag_pullback/nq_break.csv, 1509 lines, 0 diffs; grid replays + score by research/programs/flag_shape_grid.py →
out/flag_shape_grid.txt). Base: 1452 trades, per-session R +0.098 / +0.169 / +0.137 (2010-18 / 2019-22 / 2023-26).
**0 of 17 cells pass.** The current thresholds are at or near the top of every knob: loosening the pole multiple (3×) or
tightening it (5×, 6×) both lose; pole_up 0.5/0.7, every pullback band, flag-range 0.35/0.65, wick 0.6, pos 0.6, straightness
0.45/0.65, pole ≤ 10 bars and flag ≤ 8 bars all fail the both-eras rule. The one cell better in both eras with p ≤ 0.05 raw is
wick40 (a 4-tick-wick instead of half the candle: +0.052 / +0.014 R per session, p 0.022) — it does NOT survive BH-FDR over 17
cells (needs p ≤ 0.0029 at rank 1). polebars10 is the worst (−0.06 R both eras: the long poles matter). No single knob passed,
so the interaction grid was not run. Conclusion: the shape is already identified correctly; the edge is not in the thresholds.
