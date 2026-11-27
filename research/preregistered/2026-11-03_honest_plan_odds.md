# 2026-11-03 — honest payout odds for the Lucid Flex 50K plan (queue items 17-18)
Written BEFORE the run. The plan sim charges edge_lab's 1.0 pt per trade and uses walk-forward trades whose expectancy was SELECTED
(holdouts keep a median 34 % of it, strict-bar item 10). Two haircuts, alone and together:
17. cost: +0.5 pt per trade (measured book cost 1.35-1.5, ledger 2026-11-02) and a stress +1.5 pt.
18. shrinkage: each leg's trades shifted down so its 2010-24 mean R falls to 50 % (and 34 %) of what it was — net_pts −= (1 − k) × mean_net
    of that leg (the distribution's shape kept, only its centre moved).
Report ≤ 2 / 3 / 6-month odds, nothing in 12 months, EV per start, 2019-24 and 2025-26. No bar — this is the number to quote.

Follow-up added after the first run (diagnostic, no bar): edge kept 0 % — each leg centred at zero net — to show how much of the payout
odds and EV is the prop account's convexity (losses capped at the fee) rather than edge.

CORRECTION after the first run: the shrinkage subtracted ONE 2010-24 mean in points from every trade, but trades are in each era's
points (NQ 2,000 → 25,000), so 2019-26 trades were under-shifted and the 'zero-edge' control was not zero (2025-26 legs stayed far
positive). Re-run with the shift computed per leg per CALENDAR YEAR (k = 0 makes every leg exactly zero-mean in every year). The
per-year version below replaces the first table for items 18 and the control.

## Results (appended) — out/honest_plan_odds_peryear.txt is the valid table (out/honest_plan_odds.txt holds the flawed first pass)
Cost alone barely matters: +0.5 pt per trade → 46 % / 51 % unchanged; +1.5 pt → 44 % / 51 %.
Shrinkage matters a lot (per-year centring, 2019-24 | 2025-26, ≤ 3 mo / never paid in 12 mo / EV per start):
| assumption | 2019-24 | 2025-26 |
|---|---|---|
| as simulated | 46 % / 12 % / +$1,305 | 51 % / 27 % / +$2,576 |
| edge kept 50 % | 26 % / 27 % / +$401 | 34 % / 39 % / +$1,403 |
| edge kept 34 % (the median holdout retention) | 19 % / 32 % / +$94 | 29 % / 68 % / +$883 |
| + 0.5 pt cost, kept 34 % | 17 % / 34 % / +$70 | 29 % / 68 % / +$868 |
| ZERO edge (control) | 5 % / 77 % / −$201 | 27 % / 73 % / −$20 |
**The number to quote:** if the plan's legs keep the typical third to half of their measured edge, the Lucid Flex 50K plan pays within
3 months on ≈ 20-35 % of starts, and ≈ 30-40 % of $361 budgets never see a payout within a year (2025-26 worse). EV per start stays
positive but small (+$70 to +$400 in 2019-24). The zero-edge control shows the simulator is honest: no edge → 5 % and −$200.
