# 2026-11-04 — Book M passes the evaluation, the FUNDED account trades the flags (written before the run)

Founder: "the thing is flags almost come daily thats why I like it" → "which makes this good for prop firms". Hypothesis: a setup that
trades on ~50 % of sessions collects Lucid's 5 winning days (≥ $150) per payout faster than the plan's funded leg (gap retest 0.75 R,
2 MNQ). Read-only; research/programs/flag_funded.py on the audited model (final_audit_accounts.py lucid50: Lucid Flex 50K published
rules + 50 % add-on, real session clock, ≤ 4 purchases, $45.15 fee). Evaluation = Book M (3 MNQ) in every cell.

## Funded cells
- PLAN: gap retest 0.75 R, 2 MNQ.
- FLAGS: the bot's measured-move flags (out/wick_flag_replay_A.csv; green stop, ≤ 5, one position), risk-sized $130 per flag (arm B).
- FLAGS $260.
- BOTH: gap retest 2 MNQ + flags $130 on the same day (day P&L summed).
Flag trades at today's size: contracts = round(risk ÷ (stop today × $2)), ≥ 1; net = (gross R × stop today − 1.36 − 0.5 on stops) × $2
× contracts; each touches −1 R first. Half edge / zero edge per leg as usual.

## Reads
1 account (≤ 4 buys) and 4 accounts 5 sessions apart; 2019-24 every 10 sessions, 2025-26 every 5; 12 months: P(paid ≤ 3 / ≤ 6 mo),
P(none), median months to the first payout among paid, payouts per paid account, median net.

## Decision
FLAGS (or BOTH) replaces the plan's funded leg if at half edge it raises P(paid ≤ 6 months) by ≥ 5 points or cuts the median first
payout by ≥ 0.5 month, without raising P(none), in 2019-24 AND 2025-26, and the gain is larger than the same cells' gain at zero edge.

## Results
(appended after the run)
Run 2026-11-04 ~16:35 ET as written (out/flag_funded.txt). Half edge, P(paid ≤ 6 mo) / none / median first payout among the paid:
2019-24, 1 account: PLAN 52 % / 30 % / 3.7 mo; FLAGS $130 46 % / 50 % / 3.1; FLAGS $260 23 % / 71 %; BOTH 43 % / 54 % / 2.2.
2019-24, 4 accounts: PLAN 63 % / 16 % / 3.7; FLAGS $130 59 % / 34 % / 3.3; BOTH 59 % / 38 % / 2.5 (≤ 3 mo 41 % vs 29 %).
2025-26, 1 account: PLAN 72 % / 28 % / 2.6; FLAGS 72 % / 28 % / 3.2; BOTH 78 % / 22 % / 2.3. 4 accounts: PLAN 75 / 25 / 2.7; BOTH 86 / 14
/ 2.5 (36 starts, noisy). Zero edge: BOTH also cuts the median to 2.2 mo (2019-24) and raises 2025-26 ≤ 6 mo (33 → 47 %).
**Verdict: FAIL** — BOTH pays the paid accounts ~1-1.5 months sooner, but in 2019-24 it more than doubles the accounts that never pay
(30 → 54 %, 16 → 38 %), and the zero-edge control gets the same speed-up: it is the payout rule's shape (more trading days → the 5
winning days come sooner, and the larger combined risk breaks more accounts), not edge. Flags alone are slower and lose more accounts.
The plan's funded leg (gap retest 2 MNQ) stays. Re-test BOTH on forward data only.
