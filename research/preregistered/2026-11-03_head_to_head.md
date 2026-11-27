# 2026-11-03 — head-to-head: {Lucid Flex 50K, Tradeify Growth 25K} × {Lucid 5-leg book, 25K multi book} (queue item 21)
Written BEFORE the run. Same walk-forward trades, volatility-sized (points × 307 / that day's ATR, as both executors size), same honest
haircuts. Firms: Lucid Flex 50K (eval $3,000, EOD $2,000, 50 % eval consistency, ≥ 2 days, DLL $1,200 pause; funded lock +$100 once EOD
> +$2,100 or after a payout, 5 days ≥ $150, 50 % of profit, min $500, cap $2,000, × 0.9; $90.30 × 4 = $361) and Tradeify Growth 25K (official,
as growth25_official.py; $59, $300 budget). Books: L = weak → gap retest(model) → pair → eu → flag by priority, eval 4 / funded 1 per leg
(pair ×2); M = earliest of pair / cascade / weak at 4 in eval, gap retest 0.75R at 2 in funded. Rows: as measured, edge kept 50 %, edge kept
34 %. Read: which firm × book gives the best ≤ 3-month odds with the fewest never-paid budgets, per dollar of budget.

## Results (appended) — out/head_to_head.txt (≤ 3 mo / never paid in 12 mo / EV per start; 2019-24 | 2025-26)
| firm × book | as measured | edge kept 50 % | edge kept 34 % |
|---|---|---|---|
| Lucid Flex 50K × L (5 legs) | 62/24/+1,335 · 68/18/+1,816 | 43/41/+123 · 53/32/+319 | 38/46/−2 · 38/32/+345 |
| Lucid Flex 50K × M (25K multi book) | 48/23/+905 · 50/12/+662 | 37/29/+435 · 41/18/+535 | 35/38/+309 · 41/29/+373 |
| Growth 25K × L | 64/27/+2,690 · 35/9/+1,925 | 45/40/+942 · 21/74/+273 | 37/43/+681 · 18/82/+77 |
| Growth 25K × M (the current dry-run plan) | 40/48/+748 · 50/50/+712 | 28/60/+278 · 44/56/+377 | 26/60/+250 · 29/71/+280 |
- **Most robust: Lucid Flex 50K running the multi book (M).** Under the realistic haircuts it has the fewest budgets that never pay
  (29-38 % in 2019-24, 18-29 % in 2025-26), and its EV per start stays positive (+$309 to +$535) while giving 35-41 % within 3 months.
- The 5-leg book (L) is faster as measured but degrades more once the edge is shrunk (it leans on the weak-day long and eu_close_cont,
  which fail the strict bar).
- **The current dry-run plan (Growth 25K × M) is the weakest cell:** 60-71 % of budgets never pay under the haircuts. The $1,000 trail and
  the $26,500 minimum balance cost it.
- Volatility-sized trades (the executors' sizing) give higher odds than era-point sims for the same firm and book (Lucid × L 62 % vs 46 %).
  Sizing matters as much as the firm.

## CORRECTION (2026-11-03 ~08:25 ET) — re-run with the daily-loss-limit fix (out/head_to_head_dllfix.txt)
`p = max(p, −DLL)` → `p = −DLL` (the executor flattens at the limit). Book M (eval 4, funded 2) — ≤3 mo / never / EV:
| | edge as measured, 2019-24 · 2025-26 | edge kept 50 % |
|---|---|---|
| Lucid Flex 50K × M | 37 / 32 / +451 · 38 / 29 / +409 | 30 / 48 / +210 · 29 / 50 / +213 |
| Growth 25K × M | 29 / 63 / +443 · 47 / 53 / +590 | 22 / 73 / +94 · 44 / 56 / +374 |
Lucid Flex 50K × M still loses the fewest budgets, but at half edge about HALF of budgets never pay (was ~1 in 4). The 5-leg book L gets
much worse (it leaned on the weak-day leg's recovered losses).
