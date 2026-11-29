# Tradeify Growth 50K vs Lucid Pro 50K for the plan (pre-registered 2026-11-29, before the run)

Founder: "tradeify growth looks better" + the Growth rules from Tradeify's support agent (pasted 2026-11-29): evaluation — target
$3,000, end-of-day trailing drawdown, a daily loss limit that pauses the day, no consistency rule, 1-day pass; funded — 90/10, every
payout needs the balance at $53,000 (+$3,000), 5 profitable days of $150+, best day ≤ 35 % of the cycle's profit, capped by payout number.
Our bot already trades Tradeify, so the automation is proven there; the question is whether the same plan pays as well.

Program research/programs/growth_vs_lucid.py → out/growth_vs_lucid.txt. Read-only. The trade lists, costs (S1 = 1 tick each way),
starts and the Lucid account code are those of pass_big_fund_small.py / lucid_add_legs.py, unchanged. Evaluation: NY flags at 2 NQ.
Funded: the plan book (flags 1, 10:00 2, cascade 1, weak-day 1, gap retest 1 MNQ). $300 budget, stop at the first payout, 12 months.
Neither side has the wide-stop skip or the pass exit (this account code predates them); both sides share that.

## Growth rules as modelled
Drawdown $2,000 end-of-day trailing, locking at start + $100; daily loss limit $1,250 (the day stops, the account lives) in both
stages; evaluation target $3,000. Payout when balance ≥ start + $3,000 AND ≥ 5 days of ≥ $150 in the cycle AND best day ≤ 35 % of
the cycle profit. ASSUMPTIONS (not in the pasted rules): first payout cap $1,500 (our simulator's third-party figure) and the full
capped amount is withdrawable; cash = 90 % of it. Printed also with a $2,000 cap.

## Verdict (one look)
At S1 and the SAME fee ($100), Growth is "as good as Lucid" when paid within 12 months is no more than 5 points lower AND the mean net
cash is at least 80 % of Lucid's. Otherwise Lucid stays the plan. Printed without a verdict: fees $50 / $100 / $126 / $145, paid ≤ 6
months, median months, both eras, the $2,000-cap variant. No other sizes or rules after this run.

## Results
### Run 2026-11-29 (out/growth_vs_lucid.txt)
**PASS — Growth is as good as Lucid for this plan** (at $100: paid ≤ 12 mo 71 % vs 72 %, mean net cash +$737 vs +$818).
Growth is slower to the first payout: paid ≤ 6 mo 70 / 51 / 42 % at $50 / $100 / $126 vs Lucid 83 / 60 / 48 %; median months 4.2 / 4.0 / 3.8 vs 3.7 / 3.3 / 3.0.
Paid within 12 months and evaluations bought are the same (the evaluation rules are the same). Mean net cash: Growth 85-91 % of Lucid's with a
$1,500 first-payout cap, 125-130 % with a $2,000 cap — the cap is an ASSUMPTION and decides which firm pays more. By era at $100: starts → 2023
Growth 41 % vs 51 % within 6 months; starts 2024-25 64 % vs 69 %.
The fee is the larger lever on both: 6 attempts ($50) 98-99 % paid within 12 months, 3 attempts 71-72 %, 2 attempts 55 %.
