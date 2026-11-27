# 10:00 hold on ES (`hold_es`)

**Why it should work:** Pre-registered 2026-11-27 (research/preregistered/2026-11-27_hold_h1_bias_es_confirm.md): the ES trade list for the 60-minute-trend confirmation.

Market ES · real cost 0.10 pts/contract round trip · 4 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (b=1 s=0.25) net +3.37 pts/trade, t 3.77; single-test t needed for 4 variants ≈ 2.50 |
| 2 Walk-forward | pass — 386 out-of-sample trades, +3.09 pts/trade net, PF 1.73, t 3.13 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 400 seeds (need 99% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $4173 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 23.4 trades/yr · win 32% · gross +3.19 pts · net +3.09 pts/trade = $154 per ES / $12.9 per MES
- picked blind (average variant): +1237 pts total · walk-forward: +1192 · hindsight best: +2437
- months traded 166/185, positive 78

| year | trades | net pts | $ per ES |
|---|---|---|---|
| 2011 | 13 | -8 | -382 |
| 2012 | 17 | +47 | +2331 |
| 2013 | 21 | +29 | +1429 |
| 2014 | 15 | -4 | -204 |
| 2015 | 14 | -22 | -1092 |
| 2016 | 27 | +18 | +877 |
| 2017 | 19 | +3 | +129 |
| 2018 | 25 | -15 | -726 |
| 2019 | 36 | +72 | +3603 |
| 2020 | 26 | +70 | +3490 |
| 2021 | 39 | +197 | +9864 |
| 2022 | 32 | +298 | +14904 |
| 2023 | 21 | -14 | -697 |
| 2024 | 22 | +0 | +13 |
| 2025 | 31 | +83 | +4155 |
| 2026 | 28 | +438 | +21925 |

Years positive: 11/16

## Months

- positive 78/185 (42%), since 2019 50/95 (53%); longest run without a positive month 13

## Controls
Real net +1192 pts; random direction mean +181, random time mean +199, random day mean +15.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +0.31 pts/trade, n 151 |
| era 2019-22 | yes | +4.79 pts/trade, n 133 |
| era 2023-26 | yes | +4.98 pts/trade, n 102 |
| cost × 1.5 | yes | +1175 pts total |
| entry 1 bar late | yes | +1045 pts total, n 360 |
| confirm on NQ | yes | +8843 pts total, n 468 |
| plateau (variants net > 0) | yes | 100% of 4 |

## Prop (select_daily_50k, MES at 0.60 pts cost; eval → funded until breach → new eval)

| MES | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.9 | 1 | 1 | 7 | 4173 | 0.5 | 281 | 4173 |
| 4 | 14.9 | 3 | 2 | 12 | 8009 | 0.8 | 539 | 2670 |
| 6 | 14.9 | 8 | 3 | 7 | 5231 | 0.5 | 352 | 654 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| b=1 s=0.25 | 439 | +3.37 | 1.94 | 3.77 |
| b=0 s=0.25 | 439 | +3.05 | 1.61 | 3.21 |
| b=1 s=0.15 | 439 | +2.48 | 1.98 | 3.15 |
| b=0 s=0.15 | 439 | +2.34 | 1.61 | 2.75 |

_edge_lab run in 5.0 s_
