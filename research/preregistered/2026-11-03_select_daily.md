# 2026-11-03 — Tradeify Select Daily (payout any day above the buffer) vs Lucid Flex: first payout and cash in 12 months

Written BEFORE the run. Founder: "Select can increase our speed since then we can get payouts whenever we get money". Rules
(src/paper/payout_sim.hpp `select_daily_50k`, help.tradeify.co 2026-10-11, to confirm): evaluation $3,000 target, $2,000 EOD trail, 40 %
consistency, 3 days; funded: $2,000 EOD trail locking at +$100, $1,000 daily loss limit (soft), a payout ANY day the balance is above
start + $2,100 buffer and the cycle is positive — amount = min($1,250, 2 × cycle profit, profit above the buffer), ≥ $250, 90 % to the
trader. Fee $59 (40 % code), 4 attempts. Same books as the plan (eval M 3 MNQ, funded gap retest 2), plus funded G2E1 and funded 3 MNQ.
Program `research/programs/select_daily.py` (fast_ideas2.py simulator; half edge + zero-edge). Measured: first cash ≤ 1 / 2 / 3 / 6
months, never, number of payouts and net $ in 12 months, vs Lucid Flex (plan).

## Results (appended after the run)
Run 2026-11-03 ~16:00 ET as written. Output `research/programs/out/select_daily.txt`.

**Select Daily is SLOWER to the first payout, not faster.** Half edge, first cash ≤ 1 / 2 / 3 / 6 months, never:
| | 2019-24 | 2025-26 |
|---|---|---|
| Lucid Flex, plan | 1 / 16 / 35 / 59, never 31 %, +$627 | 9 / 38 / 47 / 76, never 24 %, +$579 |
| Lucid Flex, G2E1 | 5 / 24 / 43 / 55, never 45 %, +$1,204 | 21 / 44 / 56 / 68, never 32 %, +$1,962 |
| Select DAILY, G2 | 0 / 0 / 2 / 19, never 73 %, +$230 | 0 / 12 / 21 / 21, never 79 %, +$61 |
| Select DAILY, G3 | 0 / 3 / 9 / 18, never 81 % | 3 / 32 / 47 / 53, never 47 % |
| Select DAILY, G2E1 | 0 / 5 / 11 / 22, never 76 %, 3.1 payouts, +$969 | 12 / 32 / 41 / 41, never 59 %, 3.7 payouts, +$1,351 |
| Select FLEX, G2 | 3 / 16 / 33 / 51, never 45 % | 6 / 35 / 50 / 76, never 24 % |
Why: the first Daily payout needs the balance above the $2,100 buffer (≈ +$2,350 profit at the $250 minimum) and the $1,000 daily loss
limit + $2,000 trail must survive that climb — most accounts are lost before reaching it. Once above it, payouts do come often (3-4 a
year with G2E1, vs 1-2 on Lucid Flex), but the money per account is still lower than Lucid Flex. Not adopted.
