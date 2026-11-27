# Wider parameter grids for the two hand trades — a faster trigger, and skipping beyond 2 SD (pre-registered 2026-11-19, before the run)
Founder: "what about testing a grid with more parameters for our strategies and ignore beyond 2 SD. basically we need to be faster on
the trigger" → "test". Programs research/programs/m10_grid.py → out/m10_grid.txt and research/programs/flag_param_grid.py → out/flag_param_grid.txt.
A grid is a search, so NOTHING is read off the in-sample ranking: every year from 2015 trades the cell that had the highest TOTAL net R
over all earlier years (walk-forward, minimum trades below), and that walk-forward series is what is judged against today's rule.

## A. 10:00 momentum (bars data/edge_lab/cache/NQ.csv; exit = the passed ATR scale-out: half off at +1 R, the rest's stop to entry, 15:54)
720 cells = decision time T {09:40, 09:45, 09:50, 09:55, 10:00} (enter at T's open — the faster trigger) × lookback {15, 30, 45} min ×
efficiency ratio ≥ {0.20, 0.30, 0.40, 0.50} × VWAP-and-open side gates {on, off} × skip when the last close is beyond 2 SD of the 09:30
VWAP on the trade's side {off, on} × stop {0.10, 0.15, 0.20} × 14-day ATR. One trade a day. Net R at $5 (0.25 pt).
Base = today's rule: 10:00, 45 min, 0.30, gates on, no skip, 0.15. Walk-forward minimum: 60 trades in the earlier years.

## B. Flags (wick_flag_replay of config/abk_flags_config.json with one setting changed per cell, 2010-26, the bot's own code)
216 replays = pole ≥ {2, 2.5, 3, 4} × bar · wick ≥ {0.2, 0.3, 0.4} · pullback up to {0.5, 0.7, 0.9} of the pole · target {1.5, 2, 3} × pole ·
window to {11:00, 11:30}; each read with and without "skip when the close before entry is beyond 2 SD of the 09:30 VWAP on the trade's
side" (applied to the replay's trade list; a skipped flag does not let a later one in) → 432 cells. A lower pole / wick bar registers
flags sooner and more often — the faster trigger. Net R = (pts − 0.25) / |entry − stop|.
Base = pole 3, wick 0.3, pullback 0.7, target 2, to 11:30, no skip. Walk-forward minimum: 200 trades in the earlier years.

## Verdict (each strategy separately)
PASS = the walk-forward series earns MORE TOTAL net R per year than the base in 2020-24 AND in 2025-26 (by ≥ 10 % in each), with net R per
trade > 0 in both. Otherwise FAIL — the base stays.
Printed without a verdict: the base and the walk-forward by period; which cell each year picked; the average over cells of each
parameter value by period (what the grid says about that parameter, e.g. earlier decision times, the 2 SD skip); the Spearman rank
correlation of the cells' totals 2010-19 vs 2020-26 (does the ranking carry forward at all); and the in-sample best cell with its later
result, labelled as selection-biased.
