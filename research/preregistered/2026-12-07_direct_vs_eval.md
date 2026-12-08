# Direct (no evaluation) 50K accounts against the evaluation route — pre-registered 2026-12-07, before any run

Founder 2026-12-07: "find the best prop. could be direct account which is better I think".

Rules read today from third-party pages dated Oct–Dec 2026 (not the firms' own help centres — re-verify before buying):
- LucidDirect 50K: $515 list / $360.50 with a 30 % code. $2,000 end-of-day trailing loss limit, locks at +$100 once the close is above
  +$2,100. Daily loss limit $1,200, pauses the day only. Payout: cycle profit ≥ $3,000 (later $2,500), best day < 20 % of cycle profit,
  ≥ 5 profitable days in the cycle, cap $2,000 (payouts 1–3) then $2,500, min $500, 90 %, 5 payouts then the account ends. No buffer.
- Tradeify Lightning 50K: $492 list / $344.40 (30 % assumed). Same loss limit (lock assumed as Lucid's), daily loss limit $1,250 (pause).
  Payout: cycle profit ≥ $3,000 (later $2,000), best day ≤ 20 % / 25 % / 30 % for payout 1 / 2 / 3+, no minimum days, cap $2,000 ×3 then
  $2,500, min $1,000, 90 %. No stated payout count limit (none modelled). Bulenox Fast Track option 2 ($488, Rithmic native, bots allowed)
  has the same published numbers with a $1,200 daily limit — read its result from the Lightning rows.
- Reference = the current plan: Lucid Pro 50K, evaluation on the NY flags at 2 NQ, then a funded book (`prop_pipeline.run_pipeline`,
  unchanged; no stop-size skip and no pass exit, as in the 2026-11-27 test). Fees $103.20 list / $50 discount.

Data: `prop_pipeline.lists(live=True)` (refreshed lists), 1 tick slippage + $5 a contract. Starts: every session from 2021-11-26 to one
year before the lists end. Horizon 12 months from each start; a lost account is rebought the next session, no money limit.
Direct accounts: at a payout the trader takes min(cap, balance − $1,100) (leaves $1,000 above the locked floor), if ≥ the minimum.
Not modelled (same for all routes): open loss inside a trade, the move to a live account.

Books on the direct account (MNQ): flags 1 · flags 2 · flags 3 · flags 5 · all four 1/1/1/1 · the plan (flags 1, 10:00 hold 2, cascade 1,
weak 1, gap retest 1) · all four 2/2/2/2 · 3/1/3/1. Reference funded books: all four 1/1/1/1 and the plan.

Printed per route × book × fee: first cash ≤ 3 and ≤ 6 months, never, median months, accounts bought, 12-month net mean and median,
share of starts below zero, deepest out of pocket (median, 90th percentile); starts ≤ 2023 and 2024+ separately; 2 ticks slippage.

## Judged
"Direct is better" for a firm × book PASSES only if ALL hold, list fee against list fee AND discount against discount, against the
BETTER of the two reference books:
1. mean 12-month net higher, and median 12-month net not lower;
2. first cash ≤ 6 months not lower;
3. share of starts below zero not higher;
4. mean net higher in BOTH start eras (≤ 2023, 2024+);
5. mean net > 0 at 2 ticks slippage.
16 firm × book cells are judged; with that many, a single pass by a small margin is read as chance — say so.

VERDICT: PASS n of 16 / FAIL. Program research/programs/direct_vs_eval.py → out/direct_vs_eval.txt. Read-only; nothing here changes the bot.
