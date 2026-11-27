# Gap direction set, then a retest of the opening range — on the gap side 10 min before entry (`gor_side10__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). Fresh-cross filter preregistered 2026-11-10 (research/preregistered/2026-11-10_gap_retest_fresh_cross.md).

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +8.07 pts/trade, t 4.28; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 1180 out-of-sample trades, +9.31 pts/trade net, PF 1.38, t 3.96 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $2847 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 71.5 trades/yr · win 49% · gross +10.31 pts · net +9.31 pts/trade = $186 per NQ / $17.6 per MNQ
- picked blind (average variant): +10493 pts total · walk-forward: +10991 · hindsight best: +16034
- months traded 155/185, positive 102

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2012 | 10 | -15 | -296 |
| 2013 | 71 | +21 | +430 |
| 2014 | 103 | +279 | +5587 |
| 2015 | 80 | +308 | +6154 |
| 2016 | 96 | +59 | +1186 |
| 2017 | 40 | -36 | -714 |
| 2018 | 76 | -88 | -1758 |
| 2019 | 100 | +632 | +12640 |
| 2020 | 94 | +1089 | +21776 |
| 2021 | 103 | +2126 | +42514 |
| 2022 | 107 | +2865 | +57296 |
| 2023 | 94 | +1250 | +24994 |
| 2024 | 88 | +1508 | +30152 |
| 2025 | 96 | +727 | +14532 |
| 2026 | 22 | +266 | +5329 |

Years positive: 12/15

## Months

- positive 102/164 (62%), since 2019 60/90 (67%); longest run without a positive month 9

## Controls
Real net +10991 pts; random direction mean +1965, random time mean +4095, random day mean -16699.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +1.11 pts/trade, n 476 |
| era 2019-22 | yes | +16.61 pts/trade, n 404 |
| era 2023-26 | yes | +12.50 pts/trade, n 300 |
| cost × 1.5 | yes | +10375 pts total |
| entry 1 bar late | yes | +10496 pts total, n 1162 |
| confirm on ES | yes | +1714 pts total, n 1062 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 13.1 | 9 | 5 | 54 | 25619 | 4.1 | 1955 | 2847 |
| 4 | 13.1 | 40 | 17 | 39 | 24507 | 3.0 | 1870 | 613 |
| 6 | 13.1 | 71 | 20 | 46 | 40399 | 3.5 | 3083 | 569 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 1514 | +8.07 | 1.38 | 4.28 |
| stopk=0.25 | 1514 | +5.71 | 1.32 | 3.70 |

_edge_lab run in 0.5 s_
