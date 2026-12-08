# Optimising the 10:00 straight-open trade, walk-forward — pre-registered 2026-12-08 13:15 ET, before any run

Founder 2026-12-08: "add it to the test strategies and optimize" (the grid cell: straight first 25 minutes, long at 10:00).
The engine already has this trade as TrendStrategy mode `path_dir`, pd_source "mom" (paper pd_mom_1000, dry m10so_*): at the 10:00
one-minute close, the side of the last W one-minute moves when their efficiency ≥ E, price beyond the session VWAP and the 09:30
open, the path since the open straight (|close − open| ÷ range ≥ P); stop K × ATR; target T × R or hold to 15:55.
So the optimisation is over the engine's OWN knobs — what is found can be run on paper without new code.

Grid (720): W 30, 45 · E 0.3, 0.4, 0.5, 0.6, 0.7 · P 0, 0.4, 0.55, 0.7 · side long, both · K 0.15, 0.25, 0.35 · exit hold, 2 R, 1 R.
NQ 1-minute cache 2010-07 → 2026-12; entry at the 10:00 open; stop before target in a bar; cost 2.25 pts (4 ticks a side + $5).

## Walk-forward (the only judged number)
For each year Y from 2015: the setting with the highest t-statistic of net points over ALL years before Y (≥ 80 trades) is traded
in Y. The chain of those years is the optimised strategy as it could really have been run.
Compared with, on the same years: FIXED-A = today's paper default (W 45, E 0.3, P 0.55, both, K 0.25, 2 R); FIXED-B = the grid cell
in these knobs chosen now, before the run (W 30, E 0.5, P 0.55, long, K 0.25, hold).

PASS (the optimiser adds something) only if the walk-forward chain has mean net > 0 with t ≥ 2.0 over 2015-26, is positive in both
2015-20 and 2021-26, AND its total is above FIXED-A's. Otherwise FAIL: keep the default; optimising does not help.
Printed: the setting picked each year, each knob's average effect, the best settings on all years (hindsight, marked).

Whatever the verdict, two paper ids are added for a forward test: FIXED-B, and the setting the walk-forward picks for 2027.
Program research/programs/m10_straight_optimize.py → out/m10_straight_optimize.txt.
