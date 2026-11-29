# Gap direction set, then a retest of the opening range (`pad_gap_retest`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md).

Market NQ · real cost 1.00 pts/contract round trip · 1 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.25) net +4.52 pts/trade, t 3.20; single-test t needed for 1 variants ≈ 1.96 |
| 2 Walk-forward | pass — 1549 out-of-sample trades, +5.71 pts/trade net, PF 1.24, t 3.16 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 6/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $1538 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 93.9 trades/yr · win 43% · gross +6.71 pts · net +5.71 pts/trade = $114 per NQ / $10.4 per MNQ
- picked blind (average variant): +9255 pts total · walk-forward: +8843 · hindsight best: +9255
- months traded 147/185, positive 88

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 67 | -4 | -82 |
| 2012 | 34 | -101 | -2022 |
| 2013 | 74 | -94 | -1879 |
| 2014 | 98 | +139 | +2776 |
| 2015 | 109 | +85 | +1691 |
| 2016 | 80 | -182 | -3630 |
| 2017 | 39 | -19 | -373 |
| 2018 | 72 | -150 | -2996 |
| 2019 | 129 | +433 | +8654 |
| 2020 | 125 | +1578 | +31568 |
| 2021 | 128 | +1439 | +28789 |
| 2022 | 134 | +2307 | +46148 |
| 2023 | 116 | +928 | +18564 |
| 2024 | 121 | +1557 | +31141 |
| 2025 | 129 | +1129 | +22588 |
| 2026 | 94 | -204 | -4079 |

Years positive: 9/16

## Months

- positive 88/181 (49%), since 2019 60/92 (65%); longest run without a positive month 14

## Controls
Real net +8843 pts; random direction mean +1900, random time mean +4367, random day mean -23883.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | -0.57 pts/trade, n 573 |
| era 2019-22 | yes | +11.16 pts/trade, n 516 |
| era 2023-26 | yes | +7.41 pts/trade, n 460 |
| cost × 1.5 | yes | +8737 pts total |
| entry 1 bar late | yes | +8362 pts total, n 1327 |
| confirm on ES | yes | +1505 pts total, n 1352 |
| plateau (variants net > 0) | yes | 100% of 1 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.6 | 13 | 6 | 39 | 20000 | 2.7 | 1368 | 1538 |
| 4 | 14.6 | 49 | 17 | 30 | 20573 | 2.1 | 1407 | 420 |
| 6 | 14.6 | 87 | 22 | 53 | 47731 | 3.6 | 3264 | 549 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.25 | 2050 | +4.52 | 1.22 | 3.20 |

_edge_lab run in 0.8 s_
