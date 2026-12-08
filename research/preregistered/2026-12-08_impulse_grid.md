# The "perfect move" by exact time and settings — a grid chosen on 2010-19 and judged on 2020-26
Pre-registered 2026-12-08 15:10 ET, before any run. Founder: "we need to be as specific with the time and the settings".

A grid of ~17,800 cells WILL contain cells that look excellent by luck. So the cells are RANKED on 2010-07 → 2019-12 only and the
chosen ones are then read on 2020-01 → 2026-12, which they have never seen. That is the whole test.

Data: NQ 1-minute cache, regular session; 1-minute and 5-minute charts; ATR = mean range of the prior 14 sessions.
Signal (long; short the mirror), at a bar close, lookback N bars: EMA 9 above EMA 20 and both above their value 5 bars earlier;
every one of the last N closes above EMA 9; at least 75 % of the N bars closed up; efficiency ≥ E; the N-bar move ≥ M × ATR;
(BASE on) N bars ago the two averages were within 0.02 ATR. First such bar (none in the previous N). Entry = next bar's open.

## Grid
- chart: 1m, 5m · N: 5, 8, 12 · E: 0.5, 0.6, 0.75 · M: 0.05, 0.10, 0.20 · BASE: on, off · side: long, short, both
- entry half-hour: 09:30, 10:00, … 14:30 (11 buckets) · at most 3 trades a day in the cell
- exit: E9 (close under EMA 9), E20 (close under EMA 20), both with a hard stop at the entry bar's EMA 20 (R ≥ 2 pts);
  R2 (same stop, target 2 R); F10 (target 10 / stop 10 points); F20 (target 20 / stop 20). Flat 15:55. Stop before target in a bar.
Trades are scored independently (overlapping trades of one cell are not merged). Cost 0.75 pts (1 tick a side) for ranking;
2.25 pts (4 ticks a side, what the live bot paid) for the verdict.

## Protocol
1. On 2010-19: every cell with ≥ 150 trades gets a t-statistic of its net points. Rank by it.
2. The top cell and the top 10 are read on 2020-26.
3. Printed: how well 2010-19 predicts 2020-26 across all cells (rank correlation, share of cells positive in both), the mean of
   all cells by entry half-hour, and — marked as hindsight — the best 2020-26 cells.

## Verdict
PASS only if the top 2010-19 cell has, on 2020-26 at 2.25 pts cost, ≥ 100 trades, mean net > 0 and t ≥ 2.0, AND at least 5 of the
top 10 are above zero on 2020-26 at that cost. Otherwise FAIL: no time-and-settings choice made in advance survives.

Program research/programs/impulse_grid.py → out/impulse_grid.txt (+ impulse_grid_cells.csv).
