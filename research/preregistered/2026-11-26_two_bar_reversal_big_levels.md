# 2-bar reversal after a big level (pre-registered 2026-11-26, before any run) — backlog item 53

Founder: "after a level we check for 2 bar reversal", "big levels remember", "test the 2 bar reversal".

Known before the run (ledger): one-bar wick rejection and touch-bounce at levels 0 of 108; level bounces in six forms fail; flags
on levels 0 of 55. Untested: a 2-bar confirmation after the level, on the big levels only. Expected result: FAIL.

## Data
Hole-filled 1-minute caches, NQ and ES, 2010-07 → 2026-11. Cost $5 a contract = NQ 0.25 pt, ES 0.10 pt. R = entry to stop.
Periods P1 2010-19, P2 2020-26, L2 2024-11-06 →.

## Big levels (my reading of "big levels"; fixed before 09:30 of the day)
Prior-day RTH high / low · overnight high / low (18:00 → 09:29) · prior-week RTH high / low · prior-month RTH high / low.
A level above the 09:30 open is a resistance (short setup), below it a support (long setup).

## The setup (mirror for supports)
- FIRST TEST only: the first RTH bar of the day whose high reaches the level (bar k); price was below it since 09:30.
- 2-bar reversal on the chart (1-minute or 5-minute bars on the 09:30 grid), bars 09:30 → 15:29: bar 1 closes up, bar 2 closes
  down and back below the level, and the pair contains the first test (bar 1 = k and bar 2 = k + 1, or bar 1 = k − 1 and bar 2 = k).
  Pattern OPEN: bar 2 closes below bar 1's open. Pattern MID: bar 2 closes below bar 1's midpoint.
- Entry: short at the open of the 1-minute bar after bar 2. Stop 1 tick above the 2-bar high. Skipped if the entry is at or past the stop.
- Exits: 1 R target · 2 R target · no target (flat 15:55). Stop checked before the target inside a bar; everything flat at 15:55.
- One event per level per day; the same bars at two levels count once.
12 cells a market = chart (1m, 5m) × pattern (OPEN, MID) × exit (1 R, 2 R, hold). PRIMARY: 5-minute, OPEN, 2 R.

## Controls
- C1 no level: the same 2-bar pattern, same chart and exit, on the same days, where the pair's extreme is more than 0.25 ATR14
  from every big level; up to 10 a day drawn at random (seed 20261126).
- C2 shifted levels: every level moved by ±0.5 and ±1.0 ATR14 (4 sets), same detection.

## Verdict on the NQ primary cell — PASS needs all, else FAIL
1. ≥ 150 trades in P1 and in P2.
2. Mean net R > 0 with t ≥ 2 in P1 (one-sided p Holm-adjusted over the 12 NQ cells ≤ 0.05), > 0 with t ≥ 1 in P2, ≥ 0 in L2.
3. Above C1 (2010-26), Welch one-sided p ≤ 0.05.
4. Above all 4 shifted sets (2010-26 mean R).
5. ES primary cell: mean net R > 0 in P1 and in P2.
Another cell passing 1-4 is a lead to confirm, not a PASS. A PASS is a paper / dry candidate, not a trade.

## Printed without a verdict
All 12 cells for NQ and ES with win rate; the primary cell by level family and by side; events a year.

Program research/programs/two_bar_reversal_big_levels.py → out/two_bar_reversal_big_levels.txt. One run (SMOKE=1: event counts only).
No rule changes after.
