# Cascade, live triggers, stop 0.25 ATR, target 3R (`casc_rr3_s25__full`)

**Why it should work:** Same institutional open flow as strong_open; on days the open is quiet the flow often starts later in the morning (European close, delayed program orders), so re-checking at 10:30-11:30 catches it. Pre-registered 2026-10-16 (research/preregistered/2026-10-16_mega_grid.md). No-target test preregistered 2026-11-10 (research/preregistered/2026-11-10_cascade_no_target.md).

Market NQ · real cost 1.00 pts/contract round trip · 1 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (be=0 k1=0.2 k2=0.35 pr=0 rr=3 stopk=0.25) net +5.89 pts/trade, t 4.36; single-test t needed for 1 variants ≈ 1.96 |
| 2 Walk-forward | pass — 1745 out-of-sample trades, +7.93 pts/trade net, PF 1.35, t 4.30 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $2233 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 105.8 trades/yr · win 39% · gross +8.93 pts · net +7.93 pts/trade = $159 per NQ / $14.9 per MNQ
- picked blind (average variant): +14744 pts total · walk-forward: +13833 · hindsight best: +14744
- months traded 138/185, positive 80

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 28 | -69 | -1374 |
| 2012 | 88 | +199 | +3983 |
| 2013 | 151 | -35 | -704 |
| 2014 | 133 | -68 | -1366 |
| 2015 | 18 | -78 | -1555 |
| 2016 | 24 | +45 | +904 |
| 2017 | 123 | +51 | +1026 |
| 2018 | 150 | +495 | +9899 |
| 2019 | 161 | +414 | +8289 |
| 2020 | 47 | -747 | -14937 |
| 2021 | 123 | +2504 | +50084 |
| 2022 | 168 | +1887 | +37750 |
| 2023 | 156 | +373 | +7467 |
| 2024 | 160 | +5076 | +101525 |
| 2025 | 158 | +2527 | +50536 |
| 2026 | 57 | +1256 | +25126 |

Years positive: 11/16

## Months

- positive 80/175 (46%), since 2019 51/90 (57%); longest run without a positive month 22

## Controls
Real net +13833 pts; random direction mean +3463, random time mean +5878, random day mean -23241.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +0.76 pts/trade, n 715 |
| era 2019-22 | yes | +8.13 pts/trade, n 499 |
| era 2023-26 | yes | +17.39 pts/trade, n 531 |
| cost × 1.5 | yes | +13098 pts total |
| entry 1 bar late | yes | +13469 pts total, n 1463 |
| confirm on ES | yes | +876 pts total, n 1546 |
| plateau (variants net > 0) | yes | 100% of 1 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.0 | 13 | 9 | 52 | 29032 | 3.7 | 2077 | 2233 |
| 4 | 14.0 | 48 | 21 | 49 | 38688 | 3.5 | 2768 | 806 |
| 6 | 14.0 | 87 | 30 | 48 | 49858 | 3.4 | 3567 | 573 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| be=0 k1=0.2 k2=0.35 pr=0 rr=3 stopk=0.25 | 2503 | +5.89 | 1.31 | 4.36 |

_edge_lab run in 0.4 s_
