# Hold the 10:00 momentum to the close (ATR stop, break-even) (`pad_m10_hold`)

**Why it should work:** Pre-registered 2026-11-12 (research/preregistered/2026-11-12_false_discovery_audit_and_hold.md H2): same side rule as scalp_m1_1000, hold to 15:55.

Market NQ · real cost 1.00 pts/contract round trip · 1 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (s=0.15) net +15.33 pts/trade, t 4.63; single-test t needed for 1 variants ≈ 1.96 |
| 2 Walk-forward | pass — 423 out-of-sample trades, +20.72 pts/trade net, PF 2.14, t 4.63 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 400 seeds (need 99% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 6/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $27683 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 25.6 trades/yr · win 33% · gross +21.72 pts · net +20.72 pts/trade = $414 per NQ / $40.4 per MNQ
- picked blind (average variant): +8852 pts total · walk-forward: +8763 · hindsight best: +8852
- months traded 137/184, positive 69

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 12 | -16 | -318 |
| 2012 | 17 | -30 | -590 |
| 2014 | 10 | -39 | -779 |
| 2015 | 3 | -15 | -292 |
| 2016 | 33 | +8 | +168 |
| 2017 | 5 | -31 | -613 |
| 2018 | 34 | +118 | +2364 |
| 2019 | 47 | +299 | +5982 |
| 2020 | 30 | +400 | +7993 |
| 2021 | 36 | +1666 | +33311 |
| 2022 | 42 | +1104 | +22077 |
| 2023 | 30 | +1366 | +27322 |
| 2024 | 44 | +448 | +8954 |
| 2025 | 41 | +1643 | +32867 |
| 2026 | 39 | +1841 | +36816 |

Years positive: 10/15

## Months

- positive 69/183 (38%), since 2019 55/95 (58%); longest run without a positive month 44

## Controls
Real net +8763 pts; random direction mean +1984, random time mean +1381, random day mean +0.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | -0.03 pts/trade, n 114 |
| era 2019-22 | yes | +22.38 pts/trade, n 155 |
| era 2023-26 | yes | +34.40 pts/trade, n 154 |
| cost × 1.5 | yes | +8538 pts total |
| entry 1 bar late | yes | +7401 pts total, n 371 |
| confirm on ES | yes | +790 pts total, n 330 |
| plateau (variants net > 0) | yes | 100% of 1 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.7 | 1 | 1 | 38 | 27683 | 2.6 | 1881 | 27683 |
| 4 | 14.7 | 2 | 2 | 50 | 52296 | 3.4 | 3553 | 26148 |
| 6 | 14.7 | 4 | 3 | 51 | 58397 | 3.5 | 3968 | 14599 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| s=0.15 | 578 | +15.33 | 2.04 | 4.63 |

_edge_lab run in 3.1 s_
