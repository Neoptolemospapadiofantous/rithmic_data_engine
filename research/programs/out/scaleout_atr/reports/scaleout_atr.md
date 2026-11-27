# 10:00 scale-out, first target t × ATR (`scaleout_atr`)

**Why it should work:** Pre-registered 2026-11-12 (research/preregistered/2026-11-12_scaleout_atr_target.md).

Market NQ · real cost 1.00 pts/contract round trip · 5 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (t=0.15) net +9.55 pts/trade, t 4.78; single-test t needed for 5 variants ≈ 2.58 |
| 2 Walk-forward | pass — 422 out-of-sample trades, +9.74 pts/trade net, PF 2.04, t 4.26 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 400 seeds (need 99% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $5781 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 25.6 trades/yr · win 67% · gross +10.74 pts · net +9.74 pts/trade = $195 per NQ / $18.5 per MNQ
- picked blind (average variant): +3672 pts total · walk-forward: +4112 · hindsight best: +6453
- months traded 154/184, positive 91

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 11 | +1 | +17 |
| 2012 | 10 | -19 | -377 |
| 2014 | 22 | +24 | +470 |
| 2015 | 31 | -11 | -215 |
| 2016 | 33 | -56 | -1121 |
| 2017 | 8 | +17 | +339 |
| 2018 | 32 | +153 | +3058 |
| 2019 | 39 | +293 | +5851 |
| 2020 | 27 | +336 | +6729 |
| 2021 | 32 | +790 | +15806 |
| 2022 | 39 | +700 | +13993 |
| 2023 | 27 | +262 | +5239 |
| 2024 | 40 | +668 | +13355 |
| 2025 | 37 | +566 | +11327 |
| 2026 | 34 | +388 | +7762 |

Years positive: 12/15

## Months

- positive 91/183 (50%), since 2019 63/95 (66%); longest run without a positive month 19

## Controls
Real net +4112 pts; random direction mean +213, random time mean +569, random day mean +5.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +0.74 pts/trade, n 147 |
| era 2019-22 | yes | +15.47 pts/trade, n 137 |
| era 2023-26 | yes | +13.65 pts/trade, n 138 |
| cost × 1.5 | yes | +3952 pts total |
| entry 1 bar late | yes | +3197 pts total, n 396 |
| confirm on ES | yes | +429 pts total, n 313 |
| plateau (variants net > 0) | yes | 100% of 5 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.7 | 2 | 1 | 23 | 9954 | 1.6 | 676 | 4977 |
| 4 | 14.7 | 5 | 1 | 39 | 24365 | 2.6 | 1655 | 4873 |
| 6 | 14.7 | 6 | 2 | 50 | 34689 | 3.4 | 2357 | 5781 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| t=0.15 | 519 | +9.55 | 2.12 | 4.78 |
| t=0.12 | 519 | +8.92 | 2.23 | 4.77 |
| t=0.1 | 519 | +6.99 | 2.05 | 4.07 |
| t=0.08 | 519 | +5.60 | 1.92 | 3.52 |
| t=0.06 | 519 | +4.30 | 1.90 | 3.06 |

_edge_lab run in 4.6 s_
