# 2026-11-05 — Can 3 cheap accounts "sprint" to a payout on the gap-side flags? (written before the run)

Founder: "why not use 1 mini or 2 minis and trail this. or get small R. test this plan. we treat the account as a lottery. but lets say
we get 3 accounts 300 usd can we sprint ourselves to a payout". Read-only; research/programs/flag_sprint.py.

## Model
The audited Lucid Flex 50K simulator (final_audit_accounts.py rules 'lucid50': $2,000 EOD MLL locking at $50,100 once > $52,100,
$3,000 evaluation target, 2-day minimum, 50 % consistency, DLL $1,200 soft, funded payouts: 5 days ≥ $150 + positive cycle, 50 % of
profit ≤ $2,000, ≥ $500, 90 % split; real NQ session clock; fee $45.15 a purchase), the account loop of account_per_strategy.py with
the purchase cap as a parameter. The SAME strategy and size trade the evaluation and the funded phase.
Trades: arm D (gap-side flags) 2010-26 under each exit, replayed by wick_flag_replay.cpp (out/flag_exit_series/*.csv, the PBO set):
  base = 1 × pole (measured move) · t125 = 1.25 × pole · split = ½ at 1 × + ½ at 1.5 × · trail = 1 tick past the prior chart bar once
  +1 R · r1.5 / r2 = target 1.5 R / 2 R ("small R") · be = stop to entry at +1 R.
Points × 307 / that day's ATR, cost 1.36 pts + 0.5 on a stop, FIXED size n MNQ ($2/pt): n = 1, 2 MNQ and 10, 20 MNQ (= 1, 2 NQ minis).
A day's worst = the running P&L with each trade at its full stop (conservative, as in flag_gap_accounts.py).
Edge kept 100 % / 50 % (the house haircut: each trade minus half its year's mean) / 0 % (zero-edge control).

## Plans compared ($300 budget ≈ 6 purchases at $45.15)
  3 SAME   three accounts started the same day, each ≤ 2 purchases — they take the same trades (copying, same direction).
  3 STAGGER the same, starts 5 sessions apart.
  1 x6     one account at a time, ≤ 6 purchases (same budget, sequential).
Starts: every 5th session 2019-24 and every 2nd 2025-26; horizon 6 months (126 sessions); report P(any payout ≤ 1 / 2 / 3 months),
P(none in 6 months), median net $ (payouts − fees).

## Decision (fixed now)
A variant "sprints" only if at 50 % edge, in BOTH 2019-24 and 2025-26: P(any payout ≤ 3 months) ≥ 50 %, AND it beats the same variant
at ZERO edge by ≥ 15 points (else it is luck of the dice, not the flags), AND median net > $0. 7 exits × 4 sizes × 3 plans are
compared, so a lone pass among many fails is read as noise; a pass must hold for neighbouring sizes of the same exit.
If nothing passes: the answer is no — a sprint on these flags is a lottery ticket, priced by its zero-edge row.

## Results
(appended after the run)
Run 2026-11-05 as written (research/programs/flag_sprint.py → out/flag_sprint.txt; 7 exits × 4 sizes × 3 plans × 3 edges × 2 periods).
**Verdict: NO variant passes — not one reaches even 5 % paid ≤ 3 months at 50 % edge in any plan, period, exit or size.**
- At FULL edge (no haircut) the best ≤ 3-month figure anywhere is 3 % (1 NQ, base / t125 / split, 2019-24) — except one cell:
  r2 (2 R target) 1 NQ, 3 STAGGER, 2025-26: 11 % ≤ 3 mo, 48 % none, +$326 median — and 0 % / 91 % none at 50 % edge. Read as noise
  (one cell of 168, gone at the haircut, not in 2019-24, not at the neighbouring sizes).
- 1-2 MNQ: the account almost never breaches but never reaches the $3,000 evaluation target in 6 months (net = the 3 fees, −$135).
- 1-2 NQ: only ~5 R (1 NQ) or ~2.5 R (2 NQ) of drawdown room at a ~19-pt stop; normal losing runs breach every purchase (net −$271, all 6 fees spent).
- Trail, small R (1.5 R / 2 R) and break-even are no better than the measured move here either.
Reading: on the Lucid Flex 50K rules a flags-only account cannot sprint to a payout at any size or exit — small size is too slow for
the $3,000 target, large size breaches on ordinary streaks, and the 50 % consistency rule blocks the lumpy single-win days in between.
As a lottery ticket it is priced at ~100 % loss of the fees in 6 months, the same as its zero-edge row.
