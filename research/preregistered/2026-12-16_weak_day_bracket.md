# The weak-day long with a 10–40 point target (pre-registered 2026-12-16, before any run)

Founder 2026-12-16: "test the weak-day long with a 10-40 point exit".

## On record
The weak-day long (weak close → buy the next 09:30 open, sell 15:55, no stop): PF 1.19–1.29 over 2011–26, t 1.9, ~55 trades a year; on its own
exit in 2023-03 → 2026-03: +27.25 pts a trade, 57 % wins (daily_book_first). With a 1:1 bracket on ticks it LOSES: 10/10 37 %, −2.89 · 20/20 46 %, −1.73 ·
30/30 48 %, −1.42 · 40/40 48 %, −1.81 (daily_book_first, 181 trades). NEW: the same target with a wider stop or no stop, which is how the trade is built.

## Test (program weak_day_bracket.py; NQ ticks `all_ticks/` 09:30:00–15:55:00 ET, 2023-03 → 2026-03; list `weak_day_long__full.wf_trades.csv`)
Entry: long, market at the first print at or after the list's entry time + one tick. Target T = 10 / 20 / 30 / 40 points (one tick through).
Stop: 2 × T, 3 × T, or none; flat at the last print before 15:55; stop fills at its print; cost 0.25 pt. 4 × 3 = 12 cells. The 1:1 cells are re-printed as reference.

## Verdict
A cell PASSES when: win rate ≥ 60 % · mean points after cost > 0 in each of 2023-03→24-03, 24-04→25-03, 25-04→26-03 · t ≥ 3.0 ·
mean above the CONTROL, one-sided Welch p < 0.05. CONTROL = the same long at 09:30 with the same target and stop on every session that is NOT a weak-day
signal: a long with a small target and a wide stop wins often on any day, so the weak-day signal has to add to it. VERDICT PASS if any cell passes.
A pass earns a forward record only.

## Printed, not judged
Average win and average loss, worst loss, worst losing run, max drawdown; the list's own exit on the same trades.
Limits known before the run: ~180 trades, 37 months, one market, long only in a rising market.
