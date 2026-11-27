# Distance-from-the-open tests A / B / C (pre-registered 2026-11-11, before any run)

Founder: "do all" — after out/day_type_when_known.txt (a day ≥ 0.5 ATR from the 09:30 open closes on that side 86-94 %) and the
unregistered sight in 2026-11-11_session_story_tests.md (10:00 momentum hold, 40-pt stop: +$521 / +$582 a trade 2020-24 / 2025-26).
NQ 1m hole-filled cache (ET epochs), 1 NQ, $5 a round trip (0.25 pt), ATR = mean of the last 14 NY ranges, exits at the 15:54 bar
close at the latest, stop first in a shared bar, stops fill at the stop or a worse bar open. FIT 2010-19, JUDGE 2020-24, RECENT 2025-26.
Program research/programs/distance_from_open_tests.py → out/distance_from_open_tests.txt.

## A — Hold the 10:00 momentum trade to the close, stop scaled to ATR
Momentum days = m10_validate.side() ≠ 0. Enter the 10:00 open on that side. Cells: stop k × ATR, k ∈ {0.10, 0.15, 0.25}, × {plain,
break-even (stop to entry once +1 stop is reached, from the next bar)} = 6 cells. PRIMARY = k 0.15 plain (fixed now). Control: the same
days with a coin side, same exit, 200 seeds. PASS (primary) if net > 0 with t ≥ 2 in FIT and JUDGE, RECENT > 0, and above the coin p95 in
JUDGE. Other cells are reported; a cell other than the primary passing is a candidate only. Prop read (information): max drawdown per
period at 1 MNQ ($2 / pt, cost 0.91 pt) and the MNQ count that keeps the 2020-26 max drawdown ≤ $2,000.

## B — Afternoon stand-aside for the book legs
The ten edge_lab legs of path_to_300.py (data/readiness/reports/<leg>__full.wf_trades.csv, walk-forward trades, one per leg per day,
$ = (gross − 0.25) × 20). A trade entered at or after 12:00 ET is SKIPPED when |price at its entry minute (bar open) − 09:30 open| <
0.1 ATR. PASS if the skipped trades' mean $ < 0 in FIT, JUDGE and RECENT, AND the filtered JUDGE total ≥ the p95 of 200 random skips of
the same number of afternoon trades.

## C — Afternoon entry with the day's side
At 12:00 and at 13:00 (two cells): if |bar open − 09:30 open| ≥ 0.5 ATR, enter at that open on that side, hold to 15:54, no stop.
Control: the same days with a coin side (200 seeds). Also reported: "follow the move since the open" on every day at that time. PASS
(per cell) if net > 0 with t ≥ 2 in FIT and JUDGE, RECENT > 0, above the coin p95 in JUDGE.

8 cells over three tests: a lone non-primary pass with t < 3 is a candidate. No rule changes after the run.

## Result 2026-11-11 (after the run; rules unchanged) — out/distance_from_open_tests.txt
A primary (0.15 ATR, plain) FAIL on one bar: FIT +$34/tr t 1.38 (< 2); JUDGE +$513 t 3.74 (coin p95 +$281), RECENT +$826 t 2.61.
Secondary cells PASS every bar: 0.15 ATR + break-even +$51 (t 2.32) / +$517 (t 4.22) / +$409 (t 1.52); 0.25 ATR + break-even +$57
(t 2.15) / +$571 (t 3.95) / +$740 (t 2.38). By the terms above these are CANDIDATES (non-primary, FIT t < 3, 6 cells). Prop read at
1 MNQ (primary): +$2 / +$50 / +$81 a trade, win 24-39 %, max drawdown $476 / $678 / $730 → 2 MNQ fits a $2,000 drawdown. Same family
as pd_mom_1000 (paper) and the validated 10:00 plan's side rule — not a new edge, a different exit for it.
B FAIL: the skipped afternoon trades make money in JUDGE (+$147) and RECENT (+$85); filtered JUDGE total below the random-skip p95.
C FAIL: 12:00 +$12 / +$158 / +$128, 13:00 +$28 / +$150 / +$309, t ≤ 1.64; 13:00 JUDGE just above the coin p95, 12:00 below it.
