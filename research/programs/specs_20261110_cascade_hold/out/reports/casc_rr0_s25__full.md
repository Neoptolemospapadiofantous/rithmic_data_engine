# Cascade, live triggers, stop 0.25 ATR, no target (hold to 15:55) (`casc_rr0_s25__full`)

**Why it should work:** Same institutional open flow as strong_open; on days the open is quiet the flow often starts later in the morning (European close, delayed program orders), so re-checking at 10:30-11:30 catches it. Pre-registered 2026-10-16 (research/preregistered/2026-10-16_mega_grid.md). No-target test preregistered 2026-11-10 (research/preregistered/2026-11-10_cascade_no_target.md).

Market NQ · real cost 1.00 pts/contract round trip · 1 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (be=0 k1=0.2 k2=0.35 pr=0 rr=0 stopk=0.25) net +5.35 pts/trade, t 3.50; single-test t needed for 1 variants ≈ 1.96 |
| 2 Walk-forward | pass — 1713 out-of-sample trades, +7.71 pts/trade net, PF 1.32, t 3.60 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $807 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 103.8 trades/yr · win 37% · gross +8.71 pts · net +7.71 pts/trade = $154 per NQ / $14.4 per MNQ
- picked blind (average variant): +13473 pts total · walk-forward: +13215 · hindsight best: +13473
- months traded 135/185, positive 76

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2012 | 16 | +21 | +415 |
| 2013 | 135 | -64 | -1282 |
| 2014 | 160 | +64 | +1283 |
| 2015 | 18 | -122 | -2446 |
| 2016 | 36 | +159 | +3173 |
| 2017 | 156 | +299 | +5984 |
| 2018 | 150 | +1057 | +21147 |
| 2019 | 161 | +307 | +6144 |
| 2020 | 71 | -629 | -12582 |
| 2021 | 111 | +1916 | +38310 |
| 2022 | 168 | +2328 | +46559 |
| 2023 | 156 | +568 | +11352 |
| 2024 | 160 | +3102 | +62043 |
| 2025 | 158 | +2538 | +50767 |
| 2026 | 57 | +1672 | +33442 |

Years positive: 12/15

## Months

- positive 76/162 (47%), since 2019 48/90 (53%); longest run without a positive month 22

## Controls
Real net +13215 pts; random direction mean +3195, random time mean +5605, random day mean -22612.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +2.11 pts/trade, n 671 |
| era 2019-22 | yes | +7.67 pts/trade, n 511 |
| era 2023-26 | yes | +14.84 pts/trade, n 531 |
| cost × 1.5 | yes | +12086 pts total |
| entry 1 bar late | yes | +11970 pts total, n 1407 |
| confirm on ES | yes | +764 pts total, n 1304 |
| plateau (variants net > 0) | yes | 100% of 1 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 12.9 | 17 | 10 | 24 | 13721 | 1.9 | 1060 | 807 |
| 4 | 12.9 | 46 | 16 | 26 | 21909 | 2.0 | 1693 | 476 |
| 6 | 12.9 | 89 | 21 | 23 | 19578 | 1.8 | 1513 | 220 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| be=0 k1=0.2 k2=0.35 pr=0 rr=0 stopk=0.25 | 2503 | +5.35 | 1.27 | 3.50 |

_edge_lab run in 0.3 s_
