# 2026-11-03 — (1) wait for bigger payouts; (2) start evaluations after the strategy's own bad stretches

Written BEFORE the run. Founder: "more ideas" → "test all". Program `research/programs/payout_wait_and_timing.py` (fast_ideas2.py
simulator; Lucid Flex 50K; book M eval 3, funded gap retest 2; half edge + zero-edge; start every 5th session; 12 months / 6 for 2025-26).
1 PAYOUT WAIT: request a payout only when the allowed amount min($2,000, 50 % of profit) is ≥ T, T ∈ {$500 (plan), $1,000, $1,500, $2,000}.
2 START TIMING: each evaluation attempt (first and every re-buy) starts only on a day when the eval book's trailing 20-session P&L is
  (a) BELOW (b) ABOVE its trailing 250-session median — vs (c) any day (plan). Days waited count as time.
Measured: first cash ≤ 3 / ≤ 6 months, never, mean / median net $. Read: better if mean AND median net rise in both periods without
never-paid up > 5 points.

## Results (appended after the run)
Run 2026-11-03 ~16:40 ET as written. Output `research/programs/out/payout_wait_and_timing.txt`.

**Neither helps.** Half edge (≤3 / ≤6 months, never, mean / median net $ per account):
- Waiting for bigger payouts is clearly worse: T $1,000 → 10 / 30, never 55 %, +$606 / −$181 (2019-24) and 24 / 24, never 76 % (2025-26);
  T $2,000 → never 84-100 %. The trailing drawdown takes most accounts before the bigger amount is reached — take the first payout.
- Starting after the strategy's bad stretches: 2019-24 mean +$783 vs +$627, median +$319 vs +$311, but slower (31 vs 35 % ≤ 3 months);
  2025-26 mean +$515 vs +$579 — not better in both periods. Starting after good stretches is worse in 2019-24 and mixed in 2025-26.
  (The zero-edge control is noisy in the same way.) Not adopted.
