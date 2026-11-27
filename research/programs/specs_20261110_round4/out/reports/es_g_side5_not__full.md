# ES: gap side, then the opening-range retest (`es_g_side5_not__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). ES version (2026-10-17, same rule, pre-registered direction_sources). Round-4 stack preregistered 2026-11-10 (research/preregistered/2026-11-10_book_round4.md).

Market ES · real cost 0.35 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **FAIL at CONTROLS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.25) net +0.10 pts/trade, t 0.15; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 204 out-of-sample trades, +1.20 pts/trade net, PF 1.15, t 0.76 |
| 3 Controls | FAIL — beats random direction in 80%, random time in 70%, random day in 94% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 5/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $185 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 12.4 trades/yr · win 43% · gross +1.55 pts · net +1.20 pts/trade = $60 per ES / $4.8 per MES
- picked blind (average variant): +38 pts total · walk-forward: +245 · hindsight best: +659
- months traded 76/184, positive 35

| year | trades | net pts | $ per ES |
|---|---|---|---|
| 2011 | 12 | -20 | -1005 |
| 2016 | 12 | -27 | -1367 |
| 2017 | 1 | -4 | -181 |
| 2018 | 4 | -75 | -3754 |
| 2019 | 7 | +22 | +1117 |
| 2020 | 30 | +51 | +2541 |
| 2021 | 14 | -82 | -4086 |
| 2022 | 35 | +301 | +15051 |
| 2023 | 42 | +133 | +6639 |
| 2024 | 34 | +70 | +3490 |
| 2025 | 10 | -115 | -5761 |
| 2026 | 3 | -9 | -442 |

Years positive: 5/12

## Months

- positive 35/179 (20%), since 2019 32/89 (36%); longest run without a positive month 56

## Controls
Real net +245 pts; random direction mean +12, random time mean +165, random day mean -229.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | -4.35 pts/trade, n 29 |
| era 2019-22 | yes | +3.40 pts/trade, n 86 |
| era 2023-26 | yes | +0.88 pts/trade, n 89 |
| cost × 1.5 | yes | +189 pts total |
| entry 1 bar late | yes | +387 pts total, n 173 |
| confirm on NQ | no | -1184 pts total, n 147 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MES at 0.60 pts cost; eval → funded until breach → new eval)

| MES | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.4 | 3 | 1 | 1 | 451 | 0.1 | 31 | 150 |
| 4 | 14.4 | 7 | 2 | 2 | 1183 | 0.1 | 82 | 169 |
| 6 | 14.4 | 13 | 3 | 2 | 2408 | 0.1 | 168 | 185 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.25 | 449 | +0.10 | 1.02 | 0.15 |
| stopk=0.35 | 449 | +0.03 | 1.00 | 0.04 |

_edge_lab run in 0.3 s_
