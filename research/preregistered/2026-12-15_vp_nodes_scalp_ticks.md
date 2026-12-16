# Volume-profile nodes on NQ with 10 / 15 / 20 point targets, on ticks (pre-registered 2026-12-15, before any run)

Why: `vp_nodes_scalp` (same day) could not answer on 1-minute bars — the entry bar alone decides a 10-point bracket (fade wins 41 % with
stop-first and 98 % with target-first). This run uses the owned tick stream, so the order of prints is known.

## Data
Ticks: `/media/theone/381C48C51C48803C/databento_20261110/open_ticks/*.csv.zst` (NQ.c.0 trades, 09:25–11:40 ET, 2023-03 → 2026-03; T rows only).
Levels: exactly `vp_node_touches.py` from `edge_lab_live/cache/NQ.csv` — yesterday's POC, VAH, VAL, HVN, LVN, overnight POC, and a placebo
level (seed 20261215). A day is dropped when its first tick after 09:30 is more than 0.5 ATR14 from the cache's 09:30 open (contract mismatch).

## Trade (prints from 09:30:00)
A level is armed by the first print ≥ 0.05 ATR14 away from it. Touch = the first later print through the level by one tick, no later than 11:00.
FADE: limit at the level against the approach, filled at the level (a print one tick through it = filled).
THROUGH: stop order with the approach, filled at the price of that print.
Target T = 10, 15, 20 points, a limit: filled at its price when a print trades one tick through it. Stop = T or 2 × T, filled at the first print
at or beyond it, at that print's price. Whichever comes first in the tick stream. Flat at the last print before 11:39:30. One trade per level
per day. Cost 0.25 pt ($5).

## Cells: 6 levels × 2 sides × 3 targets × 2 stops = 72; the placebo's 12 as the reference
Periods A 2023-03 → 2024-03, B 2024-04 → 2025-03, C 2025-04 → 2026-03.
PASS: ≥ 30 trades in each period; mean points after cost > 0 in A, B and C; pooled t ≥ 3.3; mean above the placebo's same cell in each period.
Reported: trades, points per trade, win rate, PF per cell; count of cells with PF > 1 against the placebo's.
Program verdict: PASS when at least one cell passes. A pass is a candidate for a forward record, never a rule change.

Program research/programs/vp_nodes_scalp_ticks.py → out/vp_nodes_scalp_ticks.txt. One run.
