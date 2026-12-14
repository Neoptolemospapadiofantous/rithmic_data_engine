# Volume-profile nodes: longs only or shorts only per node (pre-registered 2026-12-14, before any run)

Founder 2026-12-14, while `2026-12-14_vp_node_touches` ran: "trade longs or shorts on only specific nodes".

## Known before the run
`vp_node_touches` (FAIL 0 of 12) has been seen: both sides pooled, every node × FADE / THROUGH is flat to negative; HVN FADE is the only
cell positive in P1 and P2 (+0.07 / +0.03 R, t 0.7). These cells split the same touches by direction, chosen after that result.

## Cells (levels, placebo, touch, stop 0.20 ATR, target 0.40 ATR, cost, periods: exactly as `vp_node_touches.py`, same seed)
Per level (POC, VAH, VAL, HVN, LVN, ONPOC), four trades:
- LONG FADE = touched from above, buy at the level.        - SHORT FADE = touched from below, sell at the level.
- LONG THROUGH = touched from below, buy through it.       - SHORT THROUGH = touched from above, sell through it.
24 judged cells; the placebo level traded the same four ways is the reference.

## Verdict per cell — PASS needs all, else FAIL
≥ 40 trades in P1 (2011-18) and P2 (2019-24), ≥ 10 in P3 (2025-26); mean R > 0 in P1, P2 and P3; P1 + P2 pooled t ≥ 3.2 (about 0.0007
one-sided, 24 cells); mean R above the placebo's same trade in P1 and P2. Program verdict: PASS when at least one cell passes.
A pass is a candidate for a forward record, never a rule change.

Program research/programs/vp_node_sides.py → out/vp_node_sides.txt. One run.
