# The 09:30–10:00 box, breakout on the gap's side only, 1:1, NQ and ES (pre-registered 2026-12-16, before this run)

Founder 2026-12-16, after `or30_box_break` (FAIL 0 of 12): "test the breakout only on the gap side".

## Already seen (so this is not blind)
`or30_box_break` printed the pooled split, unjudged: NQ X = 1.00 h gap side +0.026 / +0.025 R against −0.016 / −0.007; smaller brackets and
every ES cell negative on the gap side too. The per-period numbers and the placebo on the gap side have not been seen.
Ledger: ORB 15 on the gap side pays only on days the 10:00 path agrees; the 10:00 momentum family is the known gap-side edge.

## Test (program or30_box_break_gap.py = or30_box_break.py with ONE change)
Only the edge on the gap's side is armed: gap up (09:30 open above the prior RTH close) → buy stop above the box high only; gap down →
sell stop below the box low only. At most 1 trade a day. Everything else identical: X = 0.25 / 0.50 / 1.00 h, last entry 11:30 or 15:00,
cost $5, pessimistic fills, periods. PLACEBO = the random level on the gap's side (same draws, seed 20261216), broken the same way.
Printed, not judged: the same break against the gap.

## Verdict
A cell PASSES when: mean R after cost > 0 in each of 2010–18, 2019–24, 2025–26 · ≥ 30 trades in each · pooled t ≥ 3.3 · above the
PLACEBO mean in each period. VERDICT PASS if any of the 12 cells passes. A pass is a candidate for a forward record, never a rule change.
