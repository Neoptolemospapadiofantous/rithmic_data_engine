# S4 day short WITH a stop (pre-registered 2026-11-29, before any run)

Founder: "lets do it" (option 2 of the 2026-11-29 list). Follows `2026-11-03_s4_day_short.md`: edge_lab PASS (412 walk-forward trades,
+22 pts/trade, PF 1.57, controls 100 %) but NOT READY — no stop, so ≈ $307 of day risk per micro and R11 (risk fit) fails. Its note: "worth a
paper record with a stop chosen on 2010-24, e.g. 0.5 ATR". Does the edge survive a stop that a prop account can hold?

## Spec (research/ideas/s4_short_stop.json)
Identical to `s4_day_short` (short at 09:30, flat 15:55, `!rollwin && !postroll && pibs > 0.3`, condition c ∈ {0 any, 1 opex Friday,
2 VIX 15-18, 3 big-tech earnings session}) with ONE change: `stop = stopk × ATR`, stopk ∈ {0.35, 0.5, 0.75, 1.0} (no 0 = no-stop variant).
16 variants. edge_lab's walk-forward picks the variant each month from the previous 12 months only. Data 2010-07 → **2024-12-31** ("to");
cost 0.25 pt NQ / 0.10 pt ES (the $5-a-contract rule; the 2026-11-03 run used edge_lab's 1.00 pt default). Data file: the hole-filled
`databento_20261110/edge_lab_live/cache`.

## Verdict
edge_lab's own verdict on 2010-2024 (screen with the 16-variant bar, walk-forward, controls, robustness, prop fit), printed as is. No
holdout: S4's 2025-26 record was in its discovery sample (2026-10-11), so it cannot judge this. A PASS earns a paper record with the
stop, not a plan leg.

## Printed without a verdict
The report's gate table, walk-forward per year, and the dollar risk at the stop for 1 MNQ at the latest ATR for each stopk (stopk × ATR ×
$2 + cost) — the R11 question.

Program research/programs/s4_short_stop.py (runs build-exp/edge_lab once) → out/s4_short_stop.txt + out/s4_short_stop/ (edge_lab report).

**Amendment 1 (2026-11-29, after the first run, wrapper only):** the program looked for the report at `out/s4_short_stop/s4_short_stop.md`;
edge_lab writes `out/s4_short_stop/reports/s4_short_stop.md`, so the first run printed "FAIL — edge_lab wrote no report" while edge_lab's own
log line already read `PASS (oos 415 trades, 10.78 pts/trade net, PF 1.41)`. Path fixed and the same deterministic run repeated (FORCE=1);
spec, data and verdict rule unchanged.
