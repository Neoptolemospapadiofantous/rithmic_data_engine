# Funded stage: size up or skip the flag leg by day state (pre-registered 2026-12-10, before any run of the program)

Founder 2026-12-10, after `2026-12-10_flag_day_leads` (FAIL 0 of 7, every read better in every period, credit widening and the 10:00
signal strong in 2020-26 only): "so not significant enough but they do help" → "for our funded stage".

## Known before the run
The states were picked from about 60 reads of the same flag list on 2026-12-10 and failed the per-flag bar. This test asks a different
question — does using them change the ACCOUNT result of the funded stage — on starts whose flags were all seen. A pass is a candidate
for a dry arm and a forward record, not a rule change. Expected: FAIL (the flag leg is 1 MNQ of a 6-MNQ book; `2026-11-26_credit_sizing`
failed 0 of 4; on this account more flags have beaten better flags).

## Account and data (the plan of 2026-11-29, `prop_pipeline.py`, frozen lists `lists(live=False)`, ends 2026-11-05)
Lucid Pro 50K. Evaluation unchanged: NY flags at 2 NQ ($40 a point). Funded BASE: flags 1 · 10:00 hold 2 · cascade 1 · weak-day long 1 ·
gap retest 1 MNQ. 1 tick of slip, $50 an evaluation, $300 out of pocket at most, 12 months from every start 2021-11-26 → 2025-11-05.
Eras: A starts to 2023-12-31, B starts from 2024-01-01. Check line: BASE first cash within 6 months is printed next to the plan's
published 83 % (72 % / 96 %).
Day states as in `2026-12-10_flag_day_leads` (same definitions, same files).

## Variants — only the funded flag leg changes
- T1 2 MNQ on days the Baa − 10-year spread is wider than 20 observations before.
- T2 2 MNQ on a flag entered from 10:00 on a day the 10:00 signal fired on its side.
- T3 2 MNQ on days yesterday's close is below the prior 50-session average.
- T4 2 MNQ when T1 or T2 holds.
- F1 no flags on Fed days and in expiry week.
- F2 no flags outside the live day filter (small gap, no Fed day, no expiry week).
- C1 2 MNQ on every flag — printed as the reference for "more size", not judged.

## Verdict per variant — PASS needs all, else FAIL
1. First cash within 6 months ≥ BASE + 5 points in era A and in era B.
2. 12-month net ≥ BASE in era A and in era B.
3. T1-T4 only: over all starts the 12-month net is above the 95th percentile of 100 random tilts that double the same number of flags
   (seed 20261210; every 5th start).
Program verdict: PASS when at least one variant passes.

Program research/programs/funded_flag_tilts.py → out/funded_flag_tilts.txt. One run.
