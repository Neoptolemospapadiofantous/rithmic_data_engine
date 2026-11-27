# 2026-11-03 — start the Lucid Flex 50K evaluation only on high-VIX days? (overnight queue item 3)
Written BEFORE the run. The edge is a volatility bet; the memory notes "VIX-timed starts (≥25) promising but n tiny". Plan model as
plan_tests_20261103.py (one position a day, eval 4/leg, funded 1/leg, 4 attempts, 12 months). Starts every 2nd session 2012-01 → 2025-10.
Conditions on the PRIOR close known at the start: VIX ≥ 20, ≥ 25, VIX < 15, VIX 1-day change > 0, VIX 5-day change > +10 %, all.
Read: ≤ 3-month first-payout odds and "nothing in 12 mo", split 2012-18 / 2019-24 / 2025. Bar to adopt "wait for a high-VIX day to buy":
≤ 3-month odds ≥ +10 points over ALL in each split that has ≥ 25 qualifying starts, and the waiting time to the next qualifying day
(median calendar days) reported next to it (a wait eats the gain).

## Results (appended) — out/vix_timed_starts.txt
**FAIL in substance (technically passes the bar on one split, but that split is 2020).**
- 2012-18 is unusable for this question. At 4 MNQ, era points never reach a $3,000 target (≤ 3 mo 3 %, nothing 85 % for every condition),
  so only 2019-24 and 2025 count.
- VIX ≥ 25: 68 % vs 45 % within 3 months in 2019-24 (n 155), but 74 of those 75 wins are 2020 starts. In 2022, VIX ≥ 25 starts made
  21/65 = 32 % vs 38 % for all 2022 starts. 2025: 1/11.
- VIX ≥ 20: +10 points in 2019-24, −12 in 2025.
- VIX rising (1-day or 5-day +10 %): +2-3 points in 2019-24. In 2025, 1-day rising was −6 and 5-day +10 % was +7, on 24 starts.
- Waiting for a high-VIX day buys nothing outside the 2020 crash; buy when ready.
