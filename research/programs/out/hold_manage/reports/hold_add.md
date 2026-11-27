# 10:00 hold, managed (hold_add) (`hold_add`)

**Why it should work:** Pre-registered 2026-11-12 (research/preregistered/2026-11-12_manage_the_hold.md M2).

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (ar=1 s=0.25) net +25.56 pts/trade, t 4.23; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 423 out-of-sample trades, +28.35 pts/trade net, PF 2.06, t 3.98 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 400 seeds (need 99% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $17276 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 25.6 trades/yr · win 26% · gross +29.35 pts · net +28.35 pts/trade = $567 per NQ / $55.7 per MNQ
- picked blind (average variant): +12117 pts total · walk-forward: +11994 · hindsight best: +17949
- months traded 155/184, positive 67

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 11 | -72 | -1437 |
| 2012 | 7 | +16 | +320 |
| 2013 | 19 | -140 | -2808 |
| 2014 | 13 | +24 | +486 |
| 2015 | 15 | -56 | -1128 |
| 2016 | 38 | +15 | +307 |
| 2017 | 10 | -83 | -1656 |
| 2018 | 32 | +435 | +8695 |
| 2019 | 39 | +528 | +10557 |
| 2020 | 27 | +950 | +18998 |
| 2021 | 32 | +2014 | +40280 |
| 2022 | 39 | +2325 | +46492 |
| 2023 | 27 | +1831 | +36616 |
| 2024 | 40 | +564 | +11285 |
| 2025 | 37 | +532 | +10650 |
| 2026 | 37 | +3111 | +62215 |

Years positive: 12/16

## Months

- positive 67/183 (37%), since 2019 52/95 (55%); longest run without a positive month 18

## Controls
Real net +11994 pts; random direction mean +3059, random time mean +1911, random day mean -60.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +0.96 pts/trade, n 145 |
| era 2019-22 | yes | +42.46 pts/trade, n 137 |
| era 2023-26 | yes | +42.82 pts/trade, n 141 |
| cost × 1.5 | yes | +11797 pts total |
| entry 1 bar late | yes | +10145 pts total, n 413 |
| confirm on ES | yes | +1562 pts total, n 333 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.7 | 4 | 3 | 33 | 29554 | 2.2 | 2008 | 7389 |
| 4 | 14.7 | 3 | 2 | 44 | 51829 | 3.0 | 3521 | 17276 |
| 6 | 14.7 | 8 | 4 | 40 | 47907 | 2.7 | 3255 | 5988 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| ar=1 s=0.25 | 519 | +25.56 | 2.04 | 4.23 |
| ar=1 s=0.15 | 519 | +21.25 | 2.15 | 3.79 |

_edge_lab run in 2.9 s_
