# 10:00 hold, managed (hold_partial) (`hold_partial`)

**Why it should work:** Pre-registered 2026-11-12 (research/preregistered/2026-11-12_manage_the_hold.md M2).

Market NQ · real cost 1.00 pts/contract round trip · 4 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (pr=2 s=0.25) net +15.70 pts/trade, t 5.02; single-test t needed for 4 variants ≈ 2.50 |
| 2 Walk-forward | pass — 471 out-of-sample trades, +15.33 pts/trade net, PF 2.06, t 4.59 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 400 seeds (need 99% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $34333 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 28.5 trades/yr · win 46% · gross +16.33 pts · net +15.33 pts/trade = $307 per NQ / $29.7 per MNQ
- picked blind (average variant): +6358 pts total · walk-forward: +7218 · hindsight best: +11105
- months traded 171/184, positive 89

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 11 | -13 | -264 |
| 2012 | 16 | +49 | +981 |
| 2013 | 29 | +14 | +283 |
| 2014 | 29 | +62 | +1233 |
| 2015 | 23 | -26 | -517 |
| 2016 | 38 | +18 | +355 |
| 2017 | 15 | +41 | +826 |
| 2018 | 32 | +56 | +1122 |
| 2019 | 39 | +264 | +5273 |
| 2020 | 27 | +519 | +10379 |
| 2021 | 32 | +1065 | +21303 |
| 2022 | 39 | +1058 | +21162 |
| 2023 | 27 | +794 | +15879 |
| 2024 | 40 | +878 | +17561 |
| 2025 | 37 | +1017 | +20331 |
| 2026 | 37 | +1423 | +28461 |

Years positive: 14/16

## Months

- positive 89/183 (49%), since 2019 56/95 (59%); longest run without a positive month 12

## Controls
Real net +7218 pts; random direction mean +595, random time mean +1045, random day mean +32.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +1.04 pts/trade, n 193 |
| era 2019-22 | yes | +21.21 pts/trade, n 137 |
| era 2023-26 | yes | +29.16 pts/trade, n 141 |
| cost × 1.5 | yes | +6935 pts total |
| entry 1 bar late | yes | +5944 pts total, n 418 |
| confirm on ES | yes | +976 pts total, n 345 |
| plateau (variants net > 0) | yes | 100% of 4 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.7 | 2 | 1 | 35 | 20169 | 2.4 | 1370 | 10085 |
| 4 | 14.7 | 3 | 3 | 46 | 35547 | 3.1 | 2415 | 11849 |
| 6 | 14.7 | 2 | 2 | 63 | 68666 | 4.3 | 4665 | 34333 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| pr=2 s=0.25 | 519 | +15.70 | 2.13 | 5.02 |
| pr=1 s=0.25 | 519 | +13.54 | 1.99 | 5.07 |
| pr=2 s=0.15 | 519 | +10.24 | 2.16 | 4.48 |
| pr=1 s=0.15 | 519 | +9.55 | 2.12 | 4.78 |

_edge_lab run in 3.3 s_
