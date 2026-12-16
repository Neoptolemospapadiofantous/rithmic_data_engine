# The 10:00 entry with a delayed fill (pre-registered 2026-12-16, before any run)

Founder 2026-12-16: "run the entry-delay test now". Why: the 10 / 10 trade's median time in the trade is 3.5 s in 2025-26 (63–79 % of trades close in
under 10 s; 32 s in 2023), the backtest fills at the first print at or after 10:00:00 + one tick, and the executor reads ticks from Postgres with a delay.

## On record (NQ ticks 2023-03 → 2026-03, $5)
Gap side, 09:30–10:00 path ≥ 0.25, market at 10:00:00 + one tick, 10 / 10: 288 trades, 63 %, +2.37 pts (t 4.16); path ≥ 0.55: 170, 64 %, +2.44 (t 3.29); 20 / 20: 56 % / 62 %.
A hand delay to 10:05 was ≈ 0 on the momentum-side $300 plan (project_m10_daily_target). NEW: seconds of delay on the gap + path trade.

## Test (program m10_entry_delay.py; `all_ticks/` with microsecond stamps, 09:30:00–12:00:00 ET)
Signal as recorded (path from prints before 10:00:00 only). Entry: market at the first print at or after 10:00:00 + D, + one tick, on the gap's side.
D = 1, 3, 5, 10, 30 s (judged) and 0, 0.5, 2, 60, 300 s (printed). Bracket 1:1 of 10 and 20 points, target one tick through, stop at its print,
flat at the last print before 12:00, cost 0.25 pt. Path threshold 0.25 and 0.55. 5 delays × 2 brackets × 2 thresholds = 20 cells.

## Verdict
A cell PASSES when: win rate ≥ 55 % · mean points after cost > 0 in each of 2023-03→24-03, 24-04→25-03, 25-04→26-03 · t ≥ 3.0 ·
random-side p < 0.01 (1,000 draws, same entry print and bracket). VERDICT PASS if any cell passes: the trade survives that delay.
FAIL = the edge needs a fill in the first second and is not tradable through the Postgres feed.

## Printed, not judged
D = 0 with one and two extra ticks of entry slippage; the price move from the 10:00:00 print to the delayed entry print, in the gap's direction (how much of
the move is given up); median seconds in the trade; the same delayed gap-side entry on days WITHOUT the signal; longs and shorts separately at D = 0 and D = 3.
Limits known before the run: 37 months, one market, years already seen; D = 0 is the non-blind base.
