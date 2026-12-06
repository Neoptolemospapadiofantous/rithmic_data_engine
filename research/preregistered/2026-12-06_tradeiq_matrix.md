# TradeIQ trend system, variation matrix on NQ — pre-registered 2026-12-06, before any run

Founder 2026-12-06, after the base rule failed 0 of 12 (2026-12-06_tradeiq_three_tools.md): "and if there are other variations
matrix we can test". Same data, fills, cost (NQ 0.25 pt, ES 0.10 pt), roll / gap breaks and R definition as that file.

## Matrix: 5 × 2 × 2 × 4 × 2 × 3 × 3 = 1,440 cells on NQ
- Chart: 15m, 30m, 1h, 2h, 4h.
- Session: all hours, hold as long as the line holds | day session only (signal candle starts ≥ 09:30 and ends ≤ 15:30 ET, the
  trade is closed at the close of the candle ending 16:00 ET or the day's last candle).
- Side: both | longs only.
- Gate: EMA 13/34 + daily EMA 50 (the video) | EMA 13/34 only | daily EMA 50 only | none.
- Volume ≥ 1.2 × 20-candle mean: on | off.
- Trailing line: ATR 10 × 2 | × 3 | × 4.
- Stop: 1 | 2 | 3 × ATR 14 (R is always measured against that cell's own stop).

## Judging, fixed before the run
1. CHOOSE on 2010-07 → 2021-12 only: a cell is a candidate when it has ≥ 100 trades and mean R > 0 with t ≥ 3. With 1,440 cells
   about 2 candidates are expected from luck alone; the count is printed beside that.
2. JUDGE each candidate on 2022-01 → 2026-12, never looked at in step 1. It PASSES only if ALL hold there: ≥ 40 trades; mean R > 0
   with t ≥ 2; mean R above the 95th percentile of 500 same-size random-entry draws (random candles in the same session where that
   cell's gate and line already point the trade's way, same stop and exit, matched per year and side); and the same cell on ES has
   mean R > 0 over its whole history.
Printed, not judged: average in-sample mean R for each value of each axis; the 15 best in-sample cells with their 2022-26 result.

VERDICT: PASS n of 1,440 / FAIL. A pass is a candidate for a paper variant, nothing more.
Program research/programs/tradeiq_matrix.py → out/tradeiq_matrix.txt. Read-only.
