# Fastest first payout — one-day pass with a 40 % payout rule, or a slower pass with daily payouts (pre-registered 2026-11-27, before the run)

Founder 2026-11-27: "we either are going to get a plan which pays daily, so the plan would be to pass the account in 3 days, or the
opposite: pass in one day and have 40 % consistency on payouts. the plan is to pass asap so we can be eligible for payouts, and let a safe
plan run in order for us to reach the payout in the fastest way possible."

Seen before this file: today's three Lucid Pro runs (pass_big_fund_small, two_accounts_a_day, two_accounts_daily_budget) — first cash on
Lucid Pro sits at a median 4.5 months whatever the account count, held back by the 40 % best-day rule. LucidDaily has not been run today.

## The two account types (Lucid's own help centre, read 2026-11-19; prices as recorded then)
| | **PRO** — LucidPro 50K | **DAILY** — LucidDaily 50K, end-of-day option |
|---|---|---|
| Evaluation | +$3,000, one-day pass, no consistency, $1,200 daily loss limit | +$3,000, best day ≤ 40 % of the profit (so ≥ 3 winning days), no daily loss limit |
| Loss rule | $2,000 end-of-day trail, locks at +$100 | same |
| Funded payout | above the $2,100 buffer, cycle ≥ $500, **best day ≤ 40 % of the cycle**, cap $2,000 then $2,500 | **any day** the balance is ≥ $2,600 above start: everything above the $2,100 buffer, no cap, no consistency |
| Other | closed after a 5th payout | a day of +$8,000 moves the account to live (modelled: paid, then closed); **holding through red-folder news is a hard breach** |
| Fee used | $103.20 | $185 (third-party price list — not confirmed on Lucid's site) |
Both pay the trader 90 %.

## Pipeline
One account at a time, rebought the next session after a failure or breach, no money limit, 12 months per start, every session
2021-11-26 → 2025-11-05. Evaluation: the NY flags (deployed target) at the cell's size. Funded: the cell's book, from the session after the pass.
DAILY stands aside (evaluation and funded) on FOMC days (research/programs/inputs_calendar/fomc_days.txt, from the calendar table) —
the 14:00 release falls inside our holds. 08:30 releases are before any position. **10:00 releases (ISM and others) are NOT in our
calendar: DAILY's figures are therefore optimistic** — a flag or the 10:00 trade open across such a release would be a hard breach.
Data, cost and slippage as in the earlier files: $5 per NQ; S1 = 1 tick on every entry and stop exit (verdict); S2 double.

## Cells
Funded book (MNQ): **B** all four 1/1/1/1 · **C** all four 3/1/3/1 · **A** flags 3 + 10:00 hold 1.
PRO: evaluation at 2 NQ (today's result). DAILY: evaluation at **1 NQ** and at **2 NQ**. → 6 DAILY-vs-PRO comparisons.

## Verdict per comparison — DAILY FASTER needs all, else NOT FASTER
1. P(first cash within 3 months) ≥ PRO's + 10 points.
2. Median months to first cash ≤ PRO's − 1.0.
3. In both start groups (→ 2023-12-31; 2024-01-01 →) P(first cash within 3 months) ≥ PRO's.
4. At 2 ticks: P(first cash within 3 months) ≥ PRO's + 5 points.
5. Mean fees paid before the first cash ≤ $600 (DAILY's evaluation costs more and its 40 % rule sits in the evaluation, where fees are paid).
Printed without a verdict: P within 1 / 2 / 6 months, never paid, evaluations before the first cash, 12-month net at each plan's fee.

Program research/programs/fastest_first_payout.py → out/fastest_first_payout.txt. One run (SMOKE=1: counts only). No rule or config change after.
