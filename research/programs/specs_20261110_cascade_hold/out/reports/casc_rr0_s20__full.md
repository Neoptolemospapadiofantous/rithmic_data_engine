# Cascade, live triggers, stop 0.2 ATR, no target (hold to 15:55) (`casc_rr0_s20__full`)

**Why it should work:** Same institutional open flow as strong_open; on days the open is quiet the flow often starts later in the morning (European close, delayed program orders), so re-checking at 10:30-11:30 catches it. Pre-registered 2026-10-16 (research/preregistered/2026-10-16_mega_grid.md). No-target test preregistered 2026-11-10 (research/preregistered/2026-11-10_cascade_no_target.md).

Market NQ · real cost 1.00 pts/contract round trip · 1 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (be=0 k1=0.2 k2=0.35 pr=0 rr=0 stopk=0.2) net +5.06 pts/trade, t 3.54; single-test t needed for 1 variants ≈ 1.96 |
| 2 Walk-forward | pass — 1687 out-of-sample trades, +7.25 pts/trade net, PF 1.34, t 3.58 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $779 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 102.2 trades/yr · win 33% · gross +8.25 pts · net +7.25 pts/trade = $145 per NQ / $13.5 per MNQ
- picked blind (average variant): +12704 pts total · walk-forward: +12231 · hindsight best: +12704
- months traded 133/185, positive 79

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 11 | -91 | -1828 |
| 2012 | 16 | +35 | +700 |
| 2013 | 164 | +45 | +901 |
| 2014 | 55 | -115 | -2297 |
| 2016 | 106 | +166 | +3312 |
| 2017 | 156 | +312 | +6246 |
| 2018 | 150 | +1269 | +25373 |
| 2019 | 161 | +295 | +5906 |
| 2020 | 71 | -714 | -14288 |
| 2021 | 98 | +1481 | +29622 |
| 2022 | 168 | +2170 | +43410 |
| 2023 | 156 | +1124 | +22485 |
| 2024 | 160 | +2224 | +44475 |
| 2025 | 158 | +2517 | +50341 |
| 2026 | 57 | +1513 | +30263 |

Years positive: 12/15

## Months

- positive 79/176 (45%), since 2019 49/90 (54%); longest run without a positive month 25

## Controls
Real net +12231 pts; random direction mean +2465, random time mean +4278, random day mean -24173.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +2.46 pts/trade, n 658 |
| era 2019-22 | yes | +6.49 pts/trade, n 498 |
| era 2023-26 | yes | +13.89 pts/trade, n 531 |
| cost × 1.5 | yes | +11630 pts total |
| entry 1 bar late | yes | +11405 pts total, n 1580 |
| confirm on ES | yes | +854 pts total, n 1308 |
| plateau (variants net > 0) | yes | 100% of 1 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.1 | 14 | 9 | 19 | 10906 | 1.4 | 775 | 779 |
| 4 | 14.1 | 40 | 17 | 20 | 16112 | 1.4 | 1146 | 403 |
| 6 | 14.1 | 68 | 21 | 10 | 10258 | 0.7 | 729 | 151 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| be=0 k1=0.2 k2=0.35 pr=0 rr=0 stopk=0.2 | 2503 | +5.06 | 1.29 | 3.54 |

_edge_lab run in 1.2 s_
