# Lucid Pro 50K evaluation on 5-minute flags instead of 1-minute (pre-registered 2026-11-29, before any run)

Founder: "2 NQ flags 1m or 5m?" → (answer: the plan and its test are 1-minute) → "test the 5m".

## Why
The evaluation trades NY 1-minute flags at 2 NQ (`2026-11-27_pass_big_fund_small`). Is the same flag rule on the 5-minute chart a better
way to pass?

## Trade lists — the deployed flag rule, chart only changed
`build-exp/wick_flag_replay_gapfill` (current source; with no GAP_FILL it reproduces the stored 1-minute list
`out/flags_abkcfg_trades_filled.csv` exactly: 3,178 trades, 0 differences, checked before this registration) on
`edge_lab_filled/cache`, 2010-07-01 → 2026-11-05, config `config/abk_flags_config.json` with ONE change per list:
- 1m: unchanged (`wf_tfs "1"`) — the plan.
- 5m: `wf_tfs "5"`.
- 1m+5m: `wf_tfs "1,5"` (both charts, still ≤ 2 flags a day, one at a time).
Every other key (gap side, 09:30-11:30, earnings / CPI skip, pole ≥ 3 × bar, 5-70 % pullback, wick ≥ 30 %, target 2 × pole) unchanged.
The lists are written to `out/lucid_eval_5m_flags/`.

## Account — `pass_big_fund_small.py`'s code executed unchanged
Lucid Pro 50K rules, $300 budget, first payout, 1 tick slip (S1) unless stated, starts every session 2021-11-26 → 2025-11-05; eras
2021-23 / 2024-25. Funded book = the plan since 2026-11-29: 1-minute flags 1 · cascade 1 · weak-day 1 · gap retest 1 MNQ · 10:00 hold 2 MNQ
(the same for every alternative; only the evaluation changes).

## Alternatives vs the baseline E1 (1-minute flags at 2 NQ)
E5 = 5-minute flags at 2 NQ · E5s = 5-minute flags at 1 NQ (5-minute stops are wider; 2 NQ may break the $1,200 daily limit on one
flag) · E15 = 1m+5m flags at 2 NQ.

## An alternative passes when ALL hold
1. Paid ≤ 6 months (S1, $50) beats E1 by ≥ 5 points on the main starts.
2. Not worse than E1 by more than 5 points in either era (a no-harm bar, not a must-beat bar — the 2026-11-29 add-legs test failed on a
   ceiling).
3. Evaluations bought ≤ E1's + 0.3.
4. Net per start > 0 at $50 and at $103.20.
VERDICT: PASS (alternatives …) if any passes, else FAIL. A pass changes the plan only on the founder's word.

## Printed without a verdict
Per list: trades a year, win %, mean net points a trade, mean stop in points (risk at 2 NQ). Every alternative at S0 / S1 / S2 × $50 /
$103.20, median months, the 2020-21 unseen starts.

Program research/programs/lucid_eval_5m_flags.py → out/lucid_eval_5m_flags.txt. One run.
