# Eval passed AND first payout within one month: full search (pre-registered 2026-11-11, before any run)

Founder: "$300 × 20 sessions = 1 month — passes the prop eval and gets a payout" → "MORE MATH YOU MUST GO BEYOND".

## Series
The P1 equal-risk 12-leg mix (2026-11-11_path_to_300.md), daily $ at size fraction s of its $300/day size (~4.2 NQ), 2020-01 → 2026-11.
Daily resolution: end-of-day trails exact; INTRADAY trails (MFF Rapid funded, Apex intraday) and soft daily loss limits are
approximated on daily P&L (optimistic — stated in the result).

## Rules (src/paper/payout_sim.hpp plans(), official help-centre reads 2026-10-11 … 11-03)
lucid_flex_50k, apex_eod_50k, topstep_50k, mff_rapid_50k, select_daily_50k, select_flex_50k: eval target, eval consistency (best
day ≤ c × total profit), eval minimum days, eval daily loss; funded trail + lock, daily loss, qualifying winning days, minimum
profit / buffer, payout consistency, withdrawable share, minimum payout, cap, cash split. Eval fee: $80 (Lucid promo) / $100 others —
only used for cost.

## Grid
eval size s_e ∈ {0.15, 0.20, 0.30, 0.40, 0.60}; funded size s_f ∈ {0.10, 0.15, 0.20, 0.30}; accounts N ∈ {1, 3, 5} started 5 sessions
apart; a failed eval is re-bought the next session (unlimited within the horizon). 6 × 5 × 4 × 3 = 360 cells.

## Read-outs per cell (all start dates 2020-26; 2025-26 starts separately)
P(first payout ≤ 20 sessions), P(≤ 40), median sessions to the first payout, expected eval fees until then, expected cash of the
first payout, blown funded accounts per month after funding.

## Verdict (fixed now)
Report the best cell per firm for P(≤ 20) and for P(≤ 40), with its 2025-26 value. A plan is called "one-month plan" if P(≤ 20) ≥ 50 %
in 2020-26 AND ≥ 40 % in 2025-26 with ≤ 0.25 funded blow-ups per account per month. Nothing is bought from this alone.
Program research/programs/payout_in_a_month.py → out/payout_in_a_month.txt.

## Result 2026-11-11 (after the run; rules unchanged) — no "one-month plan" (out/payout_in_a_month.txt)
Best cell per firm, P(first payout ≤ 20 sessions) OPT / CONS (2025-26 starts), and ≤ 40 sessions:
lucid_flex_50k 4.4 / 3.0 % (8.5 / 5.0) · ≤40 29-39 % · apex_eod_50k 9.0 / 5.9 % (14.2 / 5.0) · ≤40 31-37 % · topstep_50k 5.5 / 4.3 %
(9.2 / 6.4) · ≤40 39-45 % · mff_rapid_50k 6.0 / 5.1 % (12.1 / 9.2) · ≤40 26-31 % · select_daily_50k 4.1 / 3.2 % · ≤40 22-24 % ·
select_flex_50k 1.4 / 0.9 % · ≤40 22-26 %. Best cells use the largest eval size (0.6) and 3 staggered accounts; fees ~$500-1,000.
One account: ≤ 20 sessions 1-9 %, ≤ 40 sessions 21-42 %.
Why (frictionless check, normal daily P&L, mean $300): the chance of +$6,000 before a $2,000 trailing drop within 20 sessions is
~51-53 % even with daily sd $300-700 (annual Sharpe 7-16 — 20 sessions × $300 lands on $6,000 only on the last day), 40 % at sd $1,200
(Sharpe 4.0), 31 % at sd $2,000 (Sharpe 2.4 = this mix). Real rules (consistency caps, winning-day counts, minimum payouts) and our
lumpy day distribution push it to the 1-9 % above. A first payout in ~2 months (40 sessions) is the realistic target: 30-45 % per
3-account attempt.
