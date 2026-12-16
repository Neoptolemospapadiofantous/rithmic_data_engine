# Volume-profile nodes on NQ with fixed 10 / 15 / 20 point targets (pre-registered 2026-12-15, before any run)

Founder 2026-12-15, after `vp_nodes_multi` (FAIL 0 of 48): "with 10-20 points i dont think it should be a problem with the slippage and PNL".

## On record
`vp_node_touches` (NQ) and `vp_nodes_multi` (ES, RTY, ZN, HG) used a stop of 0.20 ATR and a target of 0.40 ATR; cost there is under 0.01 R
on the index futures, so those failures are not a cost result. NEW here: the small fixed-point bracket the founder names.

## Test (NQ, `edge_lab_live/cache/NQ.csv`, levels and first-touch entry exactly as `vp_node_touches.py`, placebo seed 20261215)
Target T = 10, 15, 20 points; stop = T or 2 × T. FADE and THROUGH. Cost 0.25 pt ($5). Flat 15:55. One trade per level per day.
A 1-minute bar cannot order a 10-point stop and target inside itself, so every cell is scored twice:
LOW = stop first whenever a bar holds both, target not allowed on the entry bar · HIGH = target first, target allowed on the entry bar.
The truth lies between; a cell that fails on HIGH fails outright.
Periods (fixed points only mean the same thing at similar prices): A 2021-22, B 2023-24, C 2025-26.

## Cells: 6 levels × 2 sides × 3 targets × 2 stops = 72
PASS (on LOW): ≥ 60 trades in each period; mean points after cost > 0 in A, B and C; pooled t ≥ 3.3; mean above the placebo's same cell
in each period. Reported: win rate, PF, points per trade for LOW and HIGH; count of cells with HIGH PF > 1.
Program verdict: PASS when at least one cell passes on LOW. If cells pass on HIGH only, the verdict is FAIL with the note that
tick data is needed to decide. A pass is a candidate for a forward record, never a rule change.

Program research/programs/vp_nodes_scalp.py → out/vp_nodes_scalp.txt. One run.
