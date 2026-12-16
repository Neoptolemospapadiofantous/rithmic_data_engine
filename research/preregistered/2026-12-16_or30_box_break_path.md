# The 09:30–10:00 box, gap-side breakout, only on days the 10:00 path agrees, 1:1, NQ and ES (pre-registered 2026-12-16, before this run)

Founder 2026-12-16, after `or30_box_break_gap` (FAIL 0 of 12): "test the gap side breakout only on 10:00 path agree days".

## On record
Path × direction map (2026-10-18): entering on the gap's side at the 10:00 close on a straight path (eff ≥ 0.55) is CONFIRMED
(+28 pts/trade 2019–24, holdout positive) — the 10:00 momentum family. So a positive result here is expected from the DAY filter alone;
the question is whether waiting for the box break adds anything over entering at 10:00.

## Test (program or30_box_break_path.py = or30_box_break_gap.py with the day filter and one more control)
Day filter, known at 10:00: eff = |close of the 09:59 bar − 09:30 open| ÷ box height ≥ 0.55 AND the sign of that move = the gap's side.
On those days only: the gap-side stop entry one tick beyond the box edge, 1:1 bracket X = 0.25 / 0.50 / 1.00 h, last entry 11:30 or
15:00, cost $5, pessimistic fills. 12 cells.
Controls on the same days, same bracket and code: PLACEBO = the random gap-side level (seed 20261216) · MARKET = enter on the gap's side
at the open of the 10:00 bar (the known trade).

## Verdict
A cell PASSES when: mean R after cost > 0 in each of 2010–18, 2019–24, 2025–26 · ≥ 30 trades in each · pooled t ≥ 3.3 · above BOTH the
PLACEBO and the MARKET mean in each period. VERDICT PASS if any cell passes. A pass is a candidate for a forward record, never a rule change.
