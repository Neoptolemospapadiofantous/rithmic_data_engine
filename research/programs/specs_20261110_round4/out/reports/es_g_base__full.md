# ES: gap side, then the opening-range retest (`es_g_base__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). ES version (2026-10-17, same rule, pre-registered direction_sources). Round-4 stack preregistered 2026-11-10 (research/preregistered/2026-11-10_book_round4.md).

Market ES · real cost 0.35 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +1.14 pts/trade, t 2.95; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 1268 out-of-sample trades, +1.65 pts/trade net, PF 1.26, t 3.19 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 6/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $3236 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 76.8 trades/yr · win 45% · gross +2.00 pts · net +1.65 pts/trade = $83 per ES / $7.0 per MES
- picked blind (average variant): +2031 pts total · walk-forward: +2096 · hindsight best: +3620
- months traded 137/185, positive 76

| year | trades | net pts | $ per ES |
|---|---|---|---|
| 2011 | 35 | -61 | -3070 |
| 2014 | 72 | -40 | -1983 |
| 2015 | 42 | -66 | -3278 |
| 2016 | 110 | -43 | -2146 |
| 2017 | 39 | -18 | -888 |
| 2018 | 128 | +24 | +1207 |
| 2019 | 110 | +49 | +2430 |
| 2020 | 115 | +91 | +4553 |
| 2021 | 127 | +530 | +26479 |
| 2022 | 127 | +644 | +32186 |
| 2023 | 116 | +202 | +10089 |
| 2024 | 108 | +326 | +16284 |
| 2025 | 104 | +338 | +16884 |
| 2026 | 35 | +121 | +6075 |

Years positive: 9/14

## Months

- positive 76/180 (42%), since 2019 58/90 (64%); longest run without a positive month 29

## Controls
Real net +2096 pts; random direction mean +253, random time mean +485, random day mean -6003.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | -0.48 pts/trade, n 426 |
| era 2019-22 | yes | +2.74 pts/trade, n 479 |
| era 2023-26 | yes | +2.72 pts/trade, n 363 |
| cost × 1.5 | yes | +1993 pts total |
| entry 1 bar late | yes | +2385 pts total, n 1078 |
| confirm on NQ | yes | +11754 pts total, n 1356 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MES at 0.60 pts cost; eval → funded until breach → new eval)

| MES | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.4 | 4 | 2 | 31 | 12944 | 2.2 | 898 | 3236 |
| 4 | 14.4 | 18 | 6 | 43 | 23025 | 3.0 | 1598 | 1279 |
| 6 | 14.4 | 45 | 16 | 37 | 26179 | 2.6 | 1816 | 582 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 1851 | +1.14 | 1.21 | 2.95 |
| stopk=0.25 | 1851 | +1.06 | 1.23 | 3.32 |

_edge_lab run in 0.6 s_
