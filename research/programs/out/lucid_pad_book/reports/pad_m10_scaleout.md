# Hold the 10:00 momentum to the close (ATR stop, break-even) (`pad_m10_scaleout`)

**Why it should work:** Pre-registered 2026-11-12 (research/preregistered/2026-11-12_false_discovery_audit_and_hold.md H2): same side rule as scalp_m1_1000, hold to 15:55.

Market NQ · real cost 1.00 pts/contract round trip · 1 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (s=0.15) net +8.66 pts/trade, t 4.70; single-test t needed for 1 variants ≈ 1.96 |
| 2 Walk-forward | pass — 451 out-of-sample trades, +10.33 pts/trade net, PF 2.02, t 4.52 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 400 seeds (need 99% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $7105 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 27.3 trades/yr · win 64% · gross +11.33 pts · net +10.33 pts/trade = $207 per NQ / $19.7 per MNQ
- picked blind (average variant): +5004 pts total · walk-forward: +4657 · hindsight best: +5004
- months traded 147/184, positive 85

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 12 | -5 | -106 |
| 2012 | 12 | -5 | -95 |
| 2013 | 2 | -10 | -194 |
| 2014 | 37 | +32 | +632 |
| 2015 | 17 | +3 | +62 |
| 2016 | 25 | -36 | -725 |
| 2017 | 6 | +22 | +446 |
| 2018 | 34 | +133 | +2660 |
| 2019 | 47 | +309 | +6189 |
| 2020 | 30 | +301 | +6018 |
| 2021 | 36 | +909 | +18190 |
| 2022 | 42 | +861 | +17222 |
| 2023 | 30 | +610 | +12209 |
| 2024 | 44 | +638 | +12756 |
| 2025 | 41 | +429 | +8584 |
| 2026 | 36 | +465 | +9292 |

Years positive: 12/16

## Months

- positive 85/183 (46%), since 2019 60/95 (63%); longest run without a positive month 18

## Controls
Real net +4657 pts; random direction mean +422, random time mean +589, random day mean +0.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +0.92 pts/trade, n 145 |
| era 2019-22 | yes | +15.36 pts/trade, n 155 |
| era 2023-26 | yes | +14.19 pts/trade, n 151 |
| cost × 1.5 | yes | +4700 pts total |
| entry 1 bar late | yes | +3287 pts total, n 391 |
| confirm on ES | yes | +588 pts total, n 307 |
| plateau (variants net > 0) | yes | 100% of 1 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.7 | 2 | 1 | 26 | 11942 | 1.8 | 811 | 5971 |
| 4 | 14.7 | 4 | 1 | 43 | 28419 | 2.9 | 1931 | 7105 |
| 6 | 14.7 | 8 | 2 | 58 | 41547 | 3.9 | 2823 | 5193 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| s=0.15 | 578 | +8.66 | 2.01 | 4.70 |

_edge_lab run in 5.3 s_
