# Frequency ladder: how often can the 10–20 point gap-side trade be taken before the edge is gone (pre-registered 2026-12-16, before any run)

Founder 2026-12-16: "we want to be taking a trade as frequent as possible and use the volume profile or other indicators to increase our
probability" → (plan shown) → "run it now".

## Already seen
The base cell (path ≥ 0.55, one entry at 10:00, no profile filter) on these ticks: 10 / 10 +2.44 pts, 64 % wins; 20 / 20 +4.39, 62 %
(`or30_box_break_pts`, MARKET control). Re-entries on the 10:00 trade (2026-11-19 tight / wick re-entry) did not help. Everything else here is unseen.

## Test (program m10_frequency_ladder.py; NQ ticks with size `all_ticks/`, 09:30–12:00 ET, 2023-03 → 2026-03; day rule and `exit` fills as `or30_box_break_pts`)
Side = the gap's side every day (09:30 open against the prior RTH close). Path = signed (last print before 10:00 − first print) ÷ the 09:30–10:00 range, in the gap's direction.
1. DAY FILTER: path ≥ 0.55 · ≥ 0.40 · ≥ 0.25 · ≥ 0 · none (every gap day).
2. SCHEDULE: ONE = market at 10:00:00 · CLOCK = market at 10:00, 10:30, 11:00, 11:30 when flat · CHAIN = 10:00, then again at the first print
   after every exit, at most 4 a day, last entry 11:30.
3. PROFILE FILTER: none · POC = take an entry only when price is on the trade's side of the session POC (profile of all prints from 09:30
   to the entry, 1-point bins; long at or above it, short at or below). A CHAIN stops at the first entry the filter refuses.
Bracket 1:1 of 10 or 20 points; entry one tick of slippage; target one tick through; stop at its print; flat at the last print before 12:00; cost 0.25 pt.
5 × 3 × 2 × 2 = 60 cells.

## Verdict
A cell PASSES when: ≥ 100 trades a year · mean points after cost > 0 in each of 2023-03→24-03, 24-04→25-03, 25-04→26-03 · t on DAILY sums ≥ 3.5.
VERDICT PASS if any cell passes. Printed for every cell: trades a year, win %, points a trade, points a YEAR, the three periods, worst losing
run, largest drawdown in points. A pass is a candidate for a forward record, never a rule change.
Limits known before the run: 37 months; one market; the base cell is not blind.
