# Gap direction set, then a retest of the opening range (`g_side5_nofomc__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). Round-4 stack preregistered 2026-11-10 (research/preregistered/2026-11-10_book_round4.md).

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +8.81 pts/trade, t 4.77; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 1367 out-of-sample trades, +8.94 pts/trade net, PF 1.39, t 4.32 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $2947 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 82.8 trades/yr · win 48% · gross +9.94 pts · net +8.94 pts/trade = $179 per NQ / $16.9 per MNQ
- picked blind (average variant): +11975 pts total · walk-forward: +12218 · hindsight best: +18136
- months traded 170/185, positive 103

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 43 | -10 | -194 |
| 2012 | 69 | -143 | -2870 |
| 2013 | 75 | -3 | -69 |
| 2014 | 93 | +245 | +4898 |
| 2015 | 84 | +307 | +6131 |
| 2016 | 103 | +6 | +112 |
| 2017 | 65 | +73 | +1467 |
| 2018 | 100 | +28 | +570 |
| 2019 | 101 | +784 | +15688 |
| 2020 | 99 | +1488 | +29759 |
| 2021 | 106 | +1904 | +38077 |
| 2022 | 107 | +2473 | +49463 |
| 2023 | 98 | +1217 | +24333 |
| 2024 | 91 | +2566 | +51311 |
| 2025 | 101 | +646 | +12916 |
| 2026 | 32 | +638 | +12767 |

Years positive: 13/16

## Months

- positive 103/179 (58%), since 2019 64/90 (71%); longest run without a positive month 10

## Controls
Real net +12218 pts; random direction mean +1272, random time mean +4547, random day mean -20330.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +0.79 pts/trade, n 632 |
| era 2019-22 | yes | +16.10 pts/trade, n 413 |
| era 2023-26 | yes | +15.73 pts/trade, n 322 |
| cost × 1.5 | yes | +11654 pts total |
| entry 1 bar late | yes | +12691 pts total, n 1246 |
| confirm on ES | yes | +1848 pts total, n 1187 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.3 | 8 | 6 | 51 | 23573 | 3.6 | 1648 | 2947 |
| 4 | 14.3 | 45 | 21 | 45 | 33235 | 3.1 | 2323 | 739 |
| 6 | 14.3 | 69 | 25 | 55 | 44825 | 3.8 | 3133 | 650 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 1578 | +8.81 | 1.43 | 4.77 |
| stopk=0.25 | 1578 | +6.38 | 1.36 | 4.23 |

_edge_lab run in 0.5 s_
