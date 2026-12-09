# Scalps under the best price-action conditions — pre-registered 2026-12-09 04:40 ET, before any run

Founder 2026-12-09: "lets test doing scalps based on the best conditions for price actions".
Earlier tests scored fixed PATTERNS (flags, the clean impulse, every fleet signal) on a fixed 10 points. This one asks the question the
other way round: over ALL minutes, which price-action CONDITIONS — time, trend, straightness, place against VWAP, activity — make a
short trade work, long or short, with the target and stop scaled to the market's own 1-minute movement.

Data: NQ 1-minute, 2010-07 → 2026-12 (edge_lab_live cache), every minute of the 18:00–17:00 day. Entry at the next minute's open.
Conditions, all known at the close of the signal minute:
  slot      13 half-hours 09:30–16:00 · London 02:00–05:00, 05:00–08:00 · pre-market 08:00–09:30 · Asia 18:00–22:00, 22:00–02:00
  trend     (close − EMA 20) ÷ ATR14(1m): below −1 · −1..0 · 0..+1 · above +1
  straight  10-minute efficiency: under 0.3 · 0.3–0.6 · over 0.6
  vwap      (close − VWAP since 18:00) ÷ its SD: below −1 · −1..+1 · above +1
  activity  minute volume ÷ its 20-minute average: under 0.8 · 0.8–1.5 · over 1.5
= 1,944 cells × long / short × two scalp shapes:  A  target 1.5 × ATR14(1m), stop 1.5 ×;   B  target 1 ×, stop 2 × (high win rate).
Stop before target inside one bar; out at the close of the 30th minute if neither is hit.

Chosen on 2010-19, judged on 2020-26. A cell needs ≥ 400 trades on ≥ 150 days in each period ("many trades").
Cells are ranked on 2010-19 by the t-statistic of the DAILY sum of result in R (gross) — the cost was the same 2.25 points when NQ
was at 2,000, so ranking the early years net of cost would only rank volatility.
Judged on 2020-26 NET in points: cost 2.25 pts a trade (4 ticks a side, what the bot pays) and 0.75 (ideal), t-statistic on daily sums.
PASS only if the top 2010-19 cell is above zero on 2020-26 at 2.25 pts with daily t ≥ 2.0 AND at least 5 of the top 10 are above zero
at 2.25 pts. Printed whatever the verdict: the top 10 with both periods, the rank correlation, the average effect of each condition
value, results by slot, and (marked hindsight) the best 2020-26 cells.
Limits: entries every minute overlap inside a cell — the t-statistic uses daily sums for that reason; a real scalp takes one at a time.
Program research/programs/scalp_conditions.py → out/scalp_conditions.txt (+ scalp_conditions_cells.csv).
