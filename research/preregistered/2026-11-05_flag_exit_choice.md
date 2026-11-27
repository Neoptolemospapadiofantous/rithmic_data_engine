# 2026-11-05 — Can we tell at entry which exit a flag needs? (written before the run)

Founder: "is there a way to identify which one to use?" (measured move vs trail vs a 2 R target). Read-only;
research/programs/flag_exit_choice.py. Trades: arm D's gap-side flags (wick_flag_replay.cpp, FEAT=1) under three exits — measured move
(MM), trail, 2 R target — matched by (date, entry time, chart, side) so each flag has all three outcomes (net R at today's cost, own
stop). Information known AT ENTRY: the 13 flag measurements (chart, minute, pole/flag bars, pole ÷ bar, pullback, flag range, wick,
close position, pole_up, straightness, VWAP distance, risk ÷ bar) + gap size ÷ ATR + day ATR + the pole in R (target distance ÷ stop).

## Method
WALK-FORWARD 2016-26. Each year, on the earlier years only: for every single feature (terciles) find the best exit per tercile; keep the
feature whose per-tercile choice beat always-MM by the most on the training years; apply it to the test year. Also a 2-feature version
(3 × 3 cells, ≥ 40 training trades per cell, else MM). CHANCE: the same procedure on the flags with their three outcomes shuffled
between flags within each year (20 shuffles). Upper bound reported for scale: the perfect-hindsight choice per flag.

## Decision
Exit choice counts only if the walk-forward selector beats always-MM by ≥ +0.05 R per trade pooled 2016-26 with paired t ≥ 2, is also
better on 2023-26, and beats ≥ 19 / 20 shuffles. Otherwise: always the measured move.

## Results
(appended after the run)
Run 2026-11-05 ~01:30 Cyprus as written (out/flag_exit_choice.txt; 1,370 gap-side flags with all three exits). On these flags: MM
+0.273 R/trade, trail −0.042, 2 R +0.032; perfect hindsight best-of-three +0.968 (unreachable — it is what the choice would be worth
if it could be known). Walk-forward, choice from earlier years: one feature −0.097 R vs always-MM (paired t −2.09; 2023-26 −0.079), two
features −0.105 (t −2.33; 2023-26 −0.080); worse than always-MM in 8-9 of 11 years, and in line with shuffled flags (real beats 3/20 —
the shuffles lose about as much, which is the cost of switching away from MM on noise).
**Verdict: FAIL — nothing known at entry tells which exit a flag needs; trying to choose LOSES ~0.1 R per trade.** Always the measured
move. The gap between +0.27 and the +0.97 hindsight bound is luck you cannot see in advance.
