# ES: gap side, then the opening-range retest (`es_g_side5__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). ES version (2026-10-17, same rule, pre-registered direction_sources). Round-4 stack preregistered 2026-11-10 (research/preregistered/2026-11-10_book_round4.md).

Market ES · real cost 0.35 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +1.04 pts/trade, t 2.68; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 1168 out-of-sample trades, +1.54 pts/trade net, PF 1.25, t 2.92 |
| 3 Controls | pass — beats random direction in 99%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 6/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $1669 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 70.8 trades/yr · win 45% · gross +1.89 pts · net +1.54 pts/trade = $77 per ES / $6.5 per MES
- picked blind (average variant): +1685 pts total · walk-forward: +1803 · hindsight best: +3242
- months traded 134/185, positive 74

| year | trades | net pts | $ per ES |
|---|---|---|---|
| 2011 | 31 | -47 | -2328 |
| 2014 | 88 | +12 | +581 |
| 2015 | 42 | -65 | -3263 |
| 2016 | 117 | +36 | +1776 |
| 2017 | 46 | -24 | -1203 |
| 2018 | 96 | +29 | +1438 |
| 2019 | 104 | +24 | +1190 |
| 2020 | 98 | +99 | +4967 |
| 2021 | 117 | +436 | +21816 |
| 2022 | 122 | +525 | +26266 |
| 2023 | 91 | +114 | +5722 |
| 2024 | 85 | +188 | +9392 |
| 2025 | 97 | +414 | +20676 |
| 2026 | 34 | +63 | +3129 |

Years positive: 11/14

## Months

- positive 74/180 (41%), since 2019 55/90 (61%); longest run without a positive month 32

## Controls
Real net +1803 pts; random direction mean +363, random time mean +246, random day mean -4315.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | -0.14 pts/trade, n 420 |
| era 2019-22 | yes | +2.46 pts/trade, n 441 |
| era 2023-26 | yes | +2.54 pts/trade, n 307 |
| cost × 1.5 | yes | +1598 pts total |
| entry 1 bar late | yes | +1924 pts total, n 1086 |
| confirm on NQ | yes | +12370 pts total, n 1352 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MES at 0.60 pts cost; eval → funded until breach → new eval)

| MES | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.4 | 5 | 3 | 20 | 8344 | 1.4 | 579 | 1669 |
| 4 | 14.4 | 16 | 8 | 30 | 16251 | 2.1 | 1128 | 1016 |
| 6 | 14.4 | 37 | 13 | 22 | 16057 | 1.5 | 1114 | 434 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 1757 | +1.04 | 1.19 | 2.68 |
| stopk=0.25 | 1757 | +0.90 | 1.20 | 2.79 |

_edge_lab run in 0.5 s_
