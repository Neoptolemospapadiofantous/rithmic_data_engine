# 2026-11-03 — two add-ons to the Lucid Flex 50K plan (queue items 15-16)
Written BEFORE the run. Plan model as plan_tests_20261103.py (eval 4 / funded 1 per leg, 4 attempts, 12 months).
15. FUNDED phase only: also hold 1 MNQ long 18:00 → 07:30 ET each trading day (same prop trading day, flat long before the day session),
    real points at that day's price, cost 1.5 pts; the night's worst point is added to the day's drawdown test (conservative).
16. Days with no NQ plan trade (33 % of 2019-24 sessions): take the first ES leg that fires — es_cascade (RESEARCH-READY), else
    es_gap_or_retest — as MES at the same units ($5/pt). Variant 16b: ES legs only in the EVAL phase.
Bar (each): ≥ +5 points ≤ 3-month odds in 2019-24 and not worse in 2025-26, "nothing in 12 months" not higher.

## Follow-up 15b/15c — written after seeing item 15 and BEFORE running these (two variants only)
Item 15 made the first payout faster (≤ 2 mo 19 → 31 % / 27 → 51 %) but "nothing in 12 months" rose 12 → 20 % in 2019-24. Two risk limits:
15b — night long only until the FIRST payout (it is there to reach the 5 qualifying days sooner), then off.
15c — night long only while the funded balance is ≥ start + $500 (never when close to the floor).
Same bar as above. Two extra reads on top of the four.

## Results (appended) — out/plan_addons.txt (≤ 3 mo / nothing in 12 mo; 2019-24 | 2025-26; plan = 46 % / 12 % | 51 % / 27 %)
- 15 night long in funded: 51 % / 20 % | 83 % / 7 %, ≤ 2 mo 19 → 31 % and 27 → 51 %. FAILS the bar ("nothing" 12 → 20 % in 2019-24).
- 15b until the first payout: 51 % / 20 % | 83 % / 7 %, EV +$1,402 / +$2,579 (plan +$1,305 / +$2,576). FAILS the same way.
- 15c only at balance ≥ +$500: 48 % / 13 % | 78 % / 7 %, ≤ 2 mo 25 % / 39 %. FAILS on size (+2 points in 2019-24, bar +5), but it is the
  only version that does not raise the 2019-24 "nothing" rate.
- 16 ES legs on empty days (eval + funded): 33 % / 23 % | 54 % / 27 %. FAIL (worse: ES trades lose the account more often than they help).
- 16b ES legs in eval only: 41 % / 21 % | 49 % / 27 %. FAIL.
Read: none passes. The overnight long in the funded phase is the strongest speed lever found this week: it adds qualifying days, and its
effect is largest in 2025-26 (+27-32 points), when the overnight drift was strong. That is the same market beta that made the drift look
good in the first place, and it costs blow-ups in 2019-24. Two pre-conditions before the founder considers it: Lucid confirms 18:00-07:30
positions are allowed (same trading day, flat 16:45), and a forward paper record of the night leg.
