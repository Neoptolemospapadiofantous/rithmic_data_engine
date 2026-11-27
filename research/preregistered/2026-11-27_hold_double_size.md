# The 10:00 trade at double size in the funded book — confirmation on starts not used before (pre-registered 2026-11-27, before the run)

Founder 2026-11-27: "test the 10:00 trade at double size".
**Already tested today** as cell E2 of `2026-11-27_es_hold_in_funded_book` on starts 2021-11-26 → 2025-11-05: first cash within 6 months 66 % vs
61 %, median 4.6 vs 4.7 months, evaluations 2.7 vs 3.2, 12-month net +$4,121 vs +$3,776, losing starts 0 % vs 2 %, profit ÷ drawdown 2.54 vs
2.32 (2020-26) and 1.03 vs 0.90 (2011-19) — NOT BETTER by that file's rule (4.6 points, not 5; and 89 % vs 92 % for 2024-25 starts).
That window is therefore seen. **Not seen: starts 2020-01-02 → 2021-11-25** (474 sessions; NQ traded at 9-16k, so fixed-dollar account rules
bind less there — a weaker but untouched sample), and the 10:00 trade at 3 MNQ.

## Books
Funded = flags 1 + cascade 1 + weak-day long 1 MNQ + the NQ 10:00 hold at **1** (BASE), **2** (DOUBLE) or **3** (TRIPLE) MNQ.
Pipeline exactly as `2026-11-27_es_hold_in_funded_book` (Lucid Pro 50K, one account at a time, evaluation on the NY flags at 2 NQ, 12 months
per start, fee $103.20, 1 tick of slippage; 2 ticks as the stress).

## Verdict — DOUBLE CONFIRMED needs all four on the UNSEEN starts, else NOT CONFIRMED
1. First cash within 6 months ≥ BASE's (1 tick). 2. Mean 12-month net ≥ BASE's (1 tick).
3. Share of starts ending below zero ≤ BASE's + 2 points (1 tick). 4. Rules 1 and 2 also hold at 2 ticks.
TRIPLE is reported on both windows without a verdict (it was not a lead). If DOUBLE is confirmed it becomes the funded size of the 10:00
trade in the PLAN DOCUMENT only (docs); no dry config changes until the founder says so.

Program research/programs/hold_double_size.py → out/hold_double_size.txt. One run.
