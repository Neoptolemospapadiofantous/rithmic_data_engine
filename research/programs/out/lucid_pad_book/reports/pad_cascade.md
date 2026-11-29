# Strong-open cascade: 09:50, then 10:30/11:00/11:30 (one trade a day) (`pad_cascade`)

**Why it should work:** Same institutional open flow as strong_open; on days the open is quiet the flow often starts later in the morning (European close, delayed program orders), so re-checking at 10:30-11:30 catches it.

Market NQ · real cost 1.00 pts/contract round trip · 1 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (k1=0.25 k2=0.3 rr=2 stopk=0.25) net +3.15 pts/trade, t 2.65; single-test t needed for 1 variants ≈ 1.96 |
| 2 Walk-forward | pass — 2050 out-of-sample trades, +3.42 pts/trade net, PF 1.15, t 2.27 |
| 3 Controls | pass — beats random direction in 99%, random time in 90%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $605 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 124.2 trades/yr · win 42% · gross +4.42 pts · net +3.42 pts/trade = $68 per NQ / $5.8 per MNQ
- picked blind (average variant): +8514 pts total · walk-forward: +7004 · hindsight best: +8514
- months traded 149/185, positive 88

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 49 | -28 | -563 |
| 2012 | 133 | +301 | +6024 |
| 2013 | 174 | -29 | -586 |
| 2014 | 118 | -13 | -268 |
| 2015 | 18 | -96 | -1923 |
| 2016 | 103 | +61 | +1226 |
| 2017 | 129 | +173 | +3461 |
| 2018 | 164 | +205 | +4104 |
| 2019 | 152 | +630 | +12601 |
| 2020 | 132 | -232 | -4645 |
| 2021 | 139 | +1068 | +21353 |
| 2022 | 176 | +1098 | +21970 |
| 2023 | 106 | -420 | -8392 |
| 2024 | 128 | +3004 | +60085 |
| 2025 | 168 | +1374 | +27485 |
| 2026 | 161 | -92 | -1849 |

Years positive: 9/16

## Months

- positive 88/182 (48%), since 2019 51/95 (54%); longest run without a positive month 15

## Controls
Real net +7004 pts; random direction mean -313, random time mean +4608, random day mean -28353.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +0.65 pts/trade, n 888 |
| era 2019-22 | yes | +4.28 pts/trade, n 599 |
| era 2023-26 | yes | +6.87 pts/trade, n 563 |
| cost × 1.5 | yes | +5660 pts total |
| entry 1 bar late | yes | +8620 pts total, n 1734 |
| confirm on ES | yes | +468 pts total, n 1357 |
| plateau (variants net > 0) | yes | 100% of 1 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.6 | 20 | 8 | 25 | 12104 | 1.7 | 827 | 605 |
| 4 | 14.6 | 72 | 23 | 36 | 21992 | 2.5 | 1503 | 305 |
| 6 | 14.6 | 117 | 26 | 53 | 38199 | 3.6 | 2610 | 326 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| k1=0.25 k2=0.3 rr=2 stopk=0.25 | 2696 | +3.15 | 1.16 | 2.65 |

_edge_lab run in 0.6 s_
