# Price crosses the EMA → go that way, static stop and target (pre-registered 2026-11-27, before any run)

Founder: "test if price passes ema go the direction it goes thats it. static stop losses and profit".
Known before the run (ledger): every indicator family failed walk-forward 2010-26 (family sweep 2026-10-16), EMA × VWAP nothing. Expected: FAIL.

## Data
Hole-filled 1-minute caches, NQ and ES, 2010-07 → 2026-11, ET. Cost $5 a contract = NQ 0.25 pt, ES 0.10 pt, in points on the real trade.
ATR = mean RTH range of the 14 sessions before. Periods P1 2010-19, P2 2020-26, L2 2024-11-06 →.

## Rule
Chart 1-minute or 5-minute (09:30 grid). EMA 9 / 20 / 50 / 200 of the chart's closes, running through the whole 24-hour series.
A bar closes above the EMA after the bar before closed at or below it → long at the next 1-minute open (mirror → short).
Static stop f × ATR (0.05 / 0.10 / 0.20, tick-rounded, min 1 pt), target 1 R or 2 R, stop checked first inside a bar. One position at a
time (crosses while in a trade are ignored). Entries 09:30 → 15:29, flat at 15:55.
48 cells a market = 2 charts × 4 EMAs × 3 stops × 2 targets. PRIMARY: 5-minute, EMA 20, stop 0.10 ATR, 1 R.

## Controls
- C1 random: on each day of the primary cell, the same number of entries at random 1-minute bars 09:30 → 15:29 with a random side
  (seed 20261127), same stop / target, one at a time.
- Printed: the fade (opposite side on the same crosses) for the primary; the primary rule overnight (18:00 → 09:29, flat 09:29).

## Verdict on the NQ primary cell — PASS needs all, else FAIL
1. ≥ 150 trades in P1 and in P2.
2. Mean net R > 0 with t ≥ 2 in P1 (one-sided p Holm-adjusted over the 48 NQ cells ≤ 0.05), > 0 with t ≥ 1 in P2, ≥ 0 in L2.
3. Above C1 (2010-26), Welch one-sided p ≤ 0.05.
4. ES primary cell: mean net R > 0 in P1 and in P2.
Another cell passing 1-2 is a lead to confirm, not a PASS.

Program research/programs/ema_cross_static.py → out/ema_cross_static.txt. One run. No rule changes after.
