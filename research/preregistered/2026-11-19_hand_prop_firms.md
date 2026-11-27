# The two hand trades on prop plans WITHOUT a best-day rule on payouts (pre-registered 2026-11-19, before the run)
Founder: "run it through plans with no best-day rule" (goal stated before: steady income from prop payouts, blowing accounts is fine,
"as long as at the end of the month we make money"). Program research/programs/hand_prop_firms.py <scratch dir> → out/hand_prop_firms.txt.

Seen before writing this: on Lucid Pro 50K only 23-38 % of months end with payouts > fees, because one large day blocks the payout
under the 40 % best-day rule (traced on one account). Own account, same trades: 71-80 % of months positive.

Trades and clock as in 2026-11-19_hand_prop_sim.md (real dollars, every session 2020-01 → 2026-11-18, $2.32 a micro).
Plans: the rule tuples ALREADY CODED in research/programs/abk_monthly_firms.py / abk_allfirms.py (recorded October-November 2026 from
each firm's pages; NOT re-read today, except Lucid Pro) with the same rule logic as its sim(): 50K plans a Rithmic login can reach —
Tradeify Select Flex 50K, Tradeify Select Daily 50K, Lucid Flex 50K (evaluation 40 % / 3 days), Elite Trader Funding EOD 50K, Take
Profit Trader PRO 50K, TradeDay 50K; Lucid Pro 50K and Tradeify Growth 50K (both WITH a best-day rule) as the reference. Prices from
abk_allfirms.py PRICE (evaluation + activation on a pass).
Operation: one evaluation a week while fewer than 5 accounts are alive; the same trades on all. Sizes: evaluation flags $130 / 10:00 $600;
funded $130 / $600 and $65 / $300 (the better of the two on 2020-23 is the one read on 2024-26).
Two bounds for the trailing level and daily limits: CLOSED (the running closed P&L of the day) and PESSIMISTIC (every trade first goes
to its full stop). Intraday-trailing plans are flattered by both (open profit is not trailed) and are marked.
Reported per plan and bound: share of months with payouts > fees, median and worst month, longest run without a positive month, net $
a year, payouts a year — 2020-23 and 2024-26.
Reading: a plan is "steadier" only if its share of positive months is above Lucid Pro's in BOTH periods under the PESSIMISTIC bound.
