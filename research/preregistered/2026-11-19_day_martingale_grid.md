# Day management on the flags — martingale steps, exit at breakeven, more attempts, sizing down (pre-registered 2026-11-19, before the run)
Founder: "or do martingale on the day. up 3-4 and be. or test other ideas. do a grid" (after the tight-stop / re-entry test of the 10:00
trade). Program research/programs/day_martingale_grid.py <scratch dir> → out/day_martingale_grid.txt.

Why the flags: they are the trade with several attempts a day. Trade list = the flag rule replayed with up to FOUR flags a day
(scratch copy of config/abk_flags_config.json, max_daily_trades 4) on the hole-filled cache + the bars_1m tail; the first two flags of
a day are the current rule's. 1 U = the risk of the first flag of the day; cost 0.25 pt a contract, charged on the larger size.
Known: up to 2 flags a day beat 3 and 5 (2026-11-08); trails, small targets and stop-after-first-win all lose.

Grid (4 × 3 × 2 × 2 = 48 cells), sizes reset every day:
- size after each LOSING flag of the day × g: 0.5 (size down) · 1 (flat) · 1.5 · 2 (martingale), at most three steps (max × 8 at g = 2);
  a winning flag resets the size to 1;
- flags a day: up to 2 · 3 · 4;
- exit while the day is negative: NORMAL (the flag's own target) or BREAKEVEN (the flag is closed as soon as its open profit brings
  the day back to zero — reached only if the trade's best price BEFORE its exit got there; then the day stops);
- stop after the first winning flag of the day: no · yes.
Reported per cell, 2010-19 / 2020-24 / 2025-26: net U a day traded and a year, green days, worst day, deepest drawdown (U), largest
single position (× the base size).
PASS = net U a year above the base cell (g 1, 2 flags, normal, no stop) in all three periods AND paired day-by-day t ≥ 2 over 2010-26
AND deepest drawdown ≤ 1.25 × the base's. About 0.5 false PASS expected over 48 correlated cells.
Then (information): the base, the founder's cell (g 2, 4 flags, breakeven exit) and the best cell through the Lucid Pro account
simulation (verified rules, pessimistic bound) with the 10:00 trade unchanged.
