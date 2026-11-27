# Two evaluations a day with NO fixed budget — "100 usd 2 accounts a day" (pre-registered 2026-11-27, before the run)

Founder 2026-11-27, on `2026-11-27_two_accounts_a_day` (FAIL 0 of 6 under a $300 out-of-pocket limit): "your math is so off. 100 usd 2
accounts a day thats 6k". The $300 limit was the founder's 2026-11-24 budget; this message replaces it: up to TWO new evaluations a
day, about $100 a day, about $6,000 over three months. The earlier test therefore answered a different question. Seen before this file:
that test's output. Nothing below has been run.

## Data, cost, slippage, account rules
Exactly as `2026-11-27_two_accounts_a_day.md` (NY flags, the four funded legs, $5 per NQ, S1 = 1 tick on every entry and stop exit;
Lucid Pro 50K; funded accounts trade all four at 1 MNQ each; an account closes after its 5th payout).

## The plan tested
No money limit. Each NY flag of the day goes to the live evaluation with the highest balance that has not been stopped today (daily
loss limit) and has not passed; when there is none, a new evaluation is bought on the spot — **at most 2 purchases a day**. Lucid's own
limits apply: at most 10 evaluations and 5 funded accounts alive at once (a passed evaluation waits, not trading, until a funded slot
is free). Evaluations have no time limit and keep trading until they pass or fail. Each start runs 12 months.
Cells: evaluation size **4 NQ (full size)** and **2 NQ**.

## Reported per cell (fee $50 and $103.20)
Evaluations bought and fees paid in 12 months, funded accounts created, payouts and cash received, 12-month net, share of starts ending
below zero, the deepest the plan is out of pocket at any time (median and worst 10 %), months to first cash, months until the plan is
back above zero for good.

## Verdict per cell — PASS needs all, else FAIL
1. Mean 12-month net > one account's from the previous test (+$3,900 at $50; +$2,584 at $103.20), at BOTH fees.
2. Share of starts ending below zero ≤ 25 % at $50 and ≤ 45 % at $103.20.
3. Mean 12-month net > 0 in both start groups (→ 2023-12-31; 2024-01-01 →), fee $103.20.
4. At 2 ticks of slippage, fee $103.20: mean 12-month net > 0.
Not modelled, so every figure is an upper bound: Lucid moves a trader to live review after a 5th payout on ANY account and closes all
other accounts; intraday overlap of the funded legs; whether Lucid tolerates many identical funded accounts.

Program research/programs/two_accounts_daily_budget.py → out/two_accounts_daily_budget.txt. One run (SMOKE=1: counts only).
