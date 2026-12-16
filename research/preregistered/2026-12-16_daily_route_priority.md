# Daily routing: cascade 30 / 30, gap retest 40 / 40, the 10:00 entry 10 / 10 — one position at a time (pre-registered 2026-12-16, before any run)

Founder 2026-12-16: "create a plan where we can trade daily … get 10-40 points and get out" ("for consistency") → "run the routing test now".

## On record (all NQ ticks 2023-03 → 2026-03, $5)
Each setup alone at 1:1: 10:00 gap side path ≥ 0.25, 10/10 → 63 %, +2.37, 93/yr (t 4.16); with the session POC 20/20 → 59 %, +3.17, 78/yr;
cascade 30/30 → 55 %, +2.85, 172/yr (t 2.19); gap retest 40/40 → 56 %, +4.84, 103/yr (t 2.18). A first-trigger book incl. the weak-day long
and flags is a coin flip (daily_book_first). The brackets 30 and 40 were the best of four on these same months: the routing is in-sample by construction.

## Test (program daily_route_priority.py; entries as daily_book_first.py; `all_ticks/` 09:30:00–15:55:00 ET)
Signals: CASCADE / RETEST = the list's first trade of the day (side, time), market at the first print at or after it + one tick;
M10 = gap side, path ≥ 0.25, market at 10:00:00 + one tick. Brackets 1:1: cascade 30, retest 40, M10 = 10 (no filter) or 20 with the
session-POC filter (entry print on the trade's side of the POC of prints since 09:30). Target one tick through, stop at its print, flat at the last print before 15:55, cost 0.25 pt.
Cascade and retest at the same second: opposite sides → both dropped; same side → cascade only. M10 goes first on a tie at 10:00. Never an add while a trade is open.
Routings: R1 = the day's earliest signal, one trade · R1x2 = R1, and after a WIN one more trade from the next signal after the exit with an entry before 11:30 (after a loss: done) ·
B = decided at 10:00: M10 if it signals, else the first cascade / retest signal at or after 10:00 · CEIL = M10 on its days, else the earliest cascade / retest (uses hindsight; printed, cannot pass).
3 judged routings × 2 M10 brackets = 6 cells.

## Verdict
A cell PASSES when: ≥ 150 trade days a year · win rate ≥ 55 % · mean points a day > 0 in each of 2023-03→24-03, 24-04→25-03, 25-04→26-03 ·
t on daily sums ≥ 3.0 · points a year above the 10:00 entry alone in that cell's bracket · max drawdown ≤ 300 points · random-side control p < 0.01
(1,000 draws: every taken trade's side drawn at random, same time and bracket). VERDICT PASS if any cell passes. A pass earns a forward record only.

## Printed, not judged
Each setup alone on its bracket; cascade and retest split by: M10 signals that day on the same side / on the other side / no M10 signal; cascade / retest signals at or after 10:00 only; which setup supplied each routing's trades.
Kills the plan (stated before the run): cascade / retest on days without an M10 signal at ≤ 0 points a trade or under 52 % wins; random-side p > 0.05; any period negative; a losing run over 10.
