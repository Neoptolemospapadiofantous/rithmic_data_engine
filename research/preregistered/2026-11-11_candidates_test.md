# The two open candidates of 2026-11-11 (pre-registered before any run)

Founder: "test". Open candidates from today: (1) the fear-day long with VIX backwardation / VVIX ≥ 110 added as triggers
(2026-11-11_macro_day_holds.md: both missed the direction control by 1-2 points); (2) skip no-gap days on the cascades
(2026-11-11_leg_improvements.md T2 passed on research trades). Program research/programs/candidates_test.py → out/candidates_test.txt.

## C1 Wider fear-day long (1 MNQ, 0.91 pt cost, buy the 09:30 open, sell 15:55, no stop)
A: prior IBS ≤ 0.3 AND prior VIX ≥ 20 (the dry tradeify_day rule without the any-weakness extras) · B: prior VIX / VIX3M ≥ 1.0 ·
C: prior VVIX ≥ 110 · A∪B∪C. Per rule and period (fit 2011-19 / judge 2020-24 / recent 2025-26): trades/yr, $/trade, t, $/yr; and the
UNION's extra days (B∪C not A) alone. Control: random days held long, same count per year (200 seeds). PASS for the union if its
$/yr beats A alone in judge AND recent, the extra days' $/trade > 0 with t ≥ 2 over 2011-26, and the extra days beat the random-day p95.
(Data: VIX / VIX3M / VVIX daily files via edge_lab's loaders — day-level, known at the prior close.)

## C2 No-gap filter on the engine's own trades
The engine replays of leg_cascade_noon (2023-25, research/programs/out/legs_parity_2026-11-11.txt run) and a replay of the dry
config/abk_cascade_config.json over the same span: drop days with |09:30 open − prior close| < 0.1 day ATR. PASS per leg if $/trade rises
in 2023, 2024 AND 2025 and the kept trades earn ≥ 90 % of the total $. Then a flag in the engine is proposed (not built by this test).

## Result 2026-11-11 (after the run; rules unchanged) — both FAIL (out/candidates_test.txt; C1 run through edge_lab, specs in
research/programs/inputs_candidates/, so no separate python program was needed)
C1: A (weak close + VIX ≥ 20) PASSES edge_lab on its own: 300 walk-forward trades, +27.6 pts/trade, PF 1.57, t 2.37, all three eras +
(+12.8 / +13.4 / +94.8), every control 100 %. The ADDED days (backwardation or VVIX ≥ 110 that are not A days) LOSE: 227 trades, −13.1
pts/trade, t −1.15, random day beaten in 0 % of seeds. The union dilutes A (+10.0 pts/trade, t 1.41). The earlier vts / VVIX holds looked
positive only through their overlap with A. → keep the fear-day rule as it is.
C2: on the engine's replays the no-gap filter raises $/trade in 2023 and 2025 but not 2024 for both cascades (cascade +65.4 → +57.3,
cascade_noon +42.3 → +41.4), and the kept cascade trades earn 81 % of its $ → FAIL; the research-trade pass of T2 does not hold year by
year. No engine flag.
