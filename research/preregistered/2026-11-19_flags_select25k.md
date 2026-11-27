# Flags on a 25K account: $1,500 target, $1,000 trail (pre-registered 2026-11-19)

Founder pasted: "25k account 1500 Profit target 1000 trail then 1500 1. Account Type Select" — read as a Tradeify SELECT 25K
(evaluation +$1,500, $1,000 end-of-day trailing loss, 40 % consistency, ≥ 3 days), $50 an account, ONE account at a time,
replaced the next session. Funded rules as coded in src/paper/payout_sim.hpp (third-party sources, NOT re-read on Tradeify's
own pages): Select Flex 25K — payout every 5 winning days (≥ $100), 50 % of profit, cap $1,250; Select Daily 25K — $500 daily
loss limit, $1,100 buffer, 2× the cycle's profit, cap $600, minimum $250. The account ends at its 3rd payout (Tradeify's
move-to-live rule as read 2026-11-19).

- Flags: the current rule, base exit (wick stop + target), 2020-01 → 2026-11-05, MNQ at $2 a point, $2.32 a micro,
  pessimistic bound. Sizes: evaluation 2 / 3 / 5 / 10 MNQ × funded 1 / 2 / 3 / 5 MNQ (funded ≤ evaluation).
- Read-out per cell from 150 staggered 252-session starts: evaluation pass rate, first payout median, share paid within
  2 / 3 months, accounts bought a year, 12-month net median, worst tenth, share of starts with net > 0.
- The size is CHOSEN on starts before 2024 (highest share with net > 0, then median net) and READ on starts from 2024.
- Then, at the chosen size only: lock +1 R at +3 R against the base exit (the "smoother" request).
