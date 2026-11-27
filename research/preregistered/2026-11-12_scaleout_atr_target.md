# 10:00 scale-out with the first target scaled to the day (pre-registered 2026-11-12, before any run)

Founder: "lets do it" (R2 of 2026-11-12_reach_odds.md: the first target at the 80 % reach distance beat the fixed 15.25 pts in 2020-24
and 2025-26). Executable form: the reach table's 80 % distance at 10:00 is ≈ 0.10-0.12 day ATR, so contract 1's target = t × ATR.
edge_lab spec research/programs/inputs_hold/scaleout_atr.json: hold_m1_1000's side rule, stop 0.15 × ATR, partial_r = t / 0.15 (half off at
t × ATR, the other half's stop to entry, held to 15:55), t ∈ {0.06, 0.08, 0.10, 0.12, 0.15}; edge_lab's walk-forward picks t each month.
PASS = edge_lab PASS AND its walk-forward net pts per contract beats the fixed-15.25 scale-out per contract over the same trades in 2020-24
AND 2025-26 (computed with research/programs/hold_checks.sim at 1.0 pt cost). If PASS: m10so_t1 → tp_r = t/0.15 of the latest pick, and
m10so_hold's break-even moves at the same R. No rule changes after the run.

## Result 2026-11-12 (after the run; rules unchanged) — out/scaleout_atr/
PASS. edge_lab all five gates: walk-forward 422 trades, +9.74 pts per contract net at the 1.0-pt cost, PF 2.04, t 4.26, win 67 %;
controls 100 %; robustness 7/7 (2010-18 +0.74, 2019-22 +15.47, 2023-26 +13.65 pts/trade). Against the fixed-15.25 scale-out on the same
trades, per contract: 2011-19 +2.16 vs +2.23; 2020-24 +16.70 vs +12.41; 2025-26 +13.44 vs +3.16. Latest walk-forward pick t = 0.15 (target
1R). Applied: m10so_t1 tp_r 1.0 (tp_points 0); m10so_hold be_r 1.0 — the executor now honours be_r live (OrderManager: break-even at
be_r × the per-trade stop distance; 2 new tests in test_order_manager, 95/95; hermes-fast PASS 22/22); both units restarted 19:1x ET.
