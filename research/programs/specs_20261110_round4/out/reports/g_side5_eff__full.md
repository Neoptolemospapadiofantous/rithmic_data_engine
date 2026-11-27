# Gap direction set, then a retest of the opening range (`g_side5_eff__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). Round-4 stack preregistered 2026-11-10 (research/preregistered/2026-11-10_book_round4.md).

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +14.00 pts/trade, t 5.14; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 745 out-of-sample trades, +14.20 pts/trade net, PF 1.67, t 4.79 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $10252 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 45.2 trades/yr · win 51% · gross +15.20 pts · net +14.20 pts/trade = $284 per NQ / $27.4 per MNQ
- picked blind (average variant): +9398 pts total · walk-forward: +10582 · hindsight best: +14477
- months traded 179/185, positive 108

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 23 | -4 | -79 |
| 2012 | 44 | +98 | +1951 |
| 2013 | 50 | -30 | -593 |
| 2014 | 50 | +283 | +5669 |
| 2015 | 39 | +154 | +3088 |
| 2016 | 54 | +84 | +1687 |
| 2017 | 30 | -32 | -649 |
| 2018 | 57 | +151 | +3011 |
| 2019 | 62 | +297 | +5949 |
| 2020 | 46 | +1044 | +20873 |
| 2021 | 50 | +1626 | +32519 |
| 2022 | 60 | +1606 | +32118 |
| 2023 | 53 | +912 | +18231 |
| 2024 | 52 | +1676 | +33526 |
| 2025 | 58 | +1752 | +35039 |
| 2026 | 17 | +965 | +19307 |

Years positive: 13/16

## Months

- positive 108/179 (60%), since 2019 59/90 (66%); longest run without a positive month 11

## Controls
Real net +10582 pts; random direction mean +1428, random time mean +3638, random day mean -5709.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +2.03 pts/trade, n 347 |
| era 2019-22 | yes | +20.98 pts/trade, n 218 |
| era 2023-26 | yes | +29.47 pts/trade, n 180 |
| cost × 1.5 | yes | +10175 pts total |
| entry 1 bar late | yes | +9870 pts total, n 727 |
| confirm on ES | yes | +1242 pts total, n 732 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.3 | 3 | 3 | 62 | 30756 | 4.3 | 2155 | 10252 |
| 4 | 14.3 | 20 | 12 | 40 | 29885 | 2.8 | 2094 | 1494 |
| 6 | 14.3 | 33 | 14 | 50 | 46346 | 3.5 | 3247 | 1404 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 816 | +14.00 | 1.71 | 5.14 |
| stopk=0.25 | 816 | +9.24 | 1.52 | 4.20 |

_edge_lab run in 0.4 s_
