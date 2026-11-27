# Two evaluation accounts a day — four readings, against one account (pre-registered 2026-11-27, before the run)

Founder 2026-11-27, after `2026-11-27_pass_big_fund_small` (one account, NY flags at 2 NQ → all four at 1 MNQ each PASSED): "what I meant
was 2 accounts a day back"; asked which of four readings → "test all".

## Seen before this registration
The previous test's output (one account, stop at the first payout). The overnight lists' totals from an unregistered run today (about
+1 point a trade gross 2021-26; their dry record since 2026-11-10 is NEGATIVE, −$25 a trade over 124 trades). Nothing below has been run.

## Data
NY flags `out/flags_abkcfg_trades_filled.csv`; funded legs as in the previous test (hold_m1_1000, so_cascade__full, weak_day_long__full).
Overnight flags: `out/sess_trail_5y/{asia,china,london,pre,0830}.csv` — wick_flag_replay of the arm F rule per window, both sides, ≤ 2 a
window, 0.5 R trail, no target, 2021-11-26 → 2026-11-25 (made today with the page's settings, before this file). Asia and China/HK trades
are dated on the evening they start → moved to the next calendar day so they trade before that day's New York session.
Cost $5 per NQ in every figure. **Slippage S1 (verdict): 1 tick on every entry and every stop exit** (flags −0.25 pt, −0.50 pt when the exit
is a stop; overnight trail exits are all stops → −0.50 pt; hold / cascade / weak −0.50 pt). S2 = double.

## Account rules
Lucid Pro 50K as proved in research/lean/prop_rules: evaluation +$3,000 / $2,000 end-of-day trail locking at +$100 / $1,200 daily loss
limit ends that account's day at −$1,200 / passes when the closed balance reaches the target. Funded: payout above the $2,100 buffer,
cycle ≥ $500, best day ≤ 40 %, cap $2,000 then $2,500, 90 % to the trader, **5 payouts then the account is closed** (Lucid's live review).

## Framework (differs from the previous test — so the baseline is re-run inside it)
One start runs 12 months and does NOT stop at the first payout. Money out of pocket = fees paid − cash received, never above $300 (a payout
refills the budget). Funded accounts always trade **all four at 1 MNQ each**. Starts: every session 2021-11-26 → 2025-11-05.
Reported per cell: P(first cash within 6 months), months to first cash, evaluations bought, payouts, mean 12-month net (cash − fees),
share of starts that end below zero.

## Cells
- **V0 baseline — one account:** one lane; evaluation takes every NY flag at 2 NQ.
- **V1 one flag per account (2 NQ, 4 NQ):** two lanes; lane 1's evaluation takes only the day's FIRST flag, lane 2's only the SECOND.
- **V2 rebuy the same day (2 NQ, 4 NQ):** at most two accounts alive. The day's first flag goes to the evaluation with the higher balance;
  if that account is stopped by its daily loss limit (or passed) and a second flag comes, the second flag goes to the other evaluation —
  bought on the spot if there is none and the budget allows.
- **V3 two sessions, two accounts:** lane 1's evaluation trades the five overnight windows at 4 NQ; lane 2's the NY flags at 2 NQ.
- **V4 same trades on both:** two lanes, each evaluation takes every NY flag at 2 NQ.
A lane holds one account at a time (evaluation or funded); when it fails, breaches or is closed after 5 payouts, the lane buys again next session.

## Verdict per cell (6 cells) — BETTER than one account needs all, else NOT BETTER
At S1:
1. fee $50: P(first cash ≤ 6 months) ≥ V0's + 5 points AND mean 12-month net > V0's.
2. fee $103.20: mean 12-month net > V0's.
3. Era: mean 12-month net > V0's in BOTH start groups (→ 2023-12-31, 2024-01-01 →), fee $50.
4. Share of starts ending below zero ≤ V0's + 5 points (fee $50).
V3 can be BETTER only as "candidate — overnight unverified" (its dry record disagrees with its replay); S2 is printed for every cell.
Starts overlap: no p-values; 6 cells, a single BETTER is reported as 1 of 6.

Program research/programs/two_accounts_a_day.py → out/two_accounts_a_day.txt. One run (SMOKE=1: counts only). No rule or config changes after.
