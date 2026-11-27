# Gap direction set, then a retest of the opening range (`g_eff__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). Round-4 stack preregistered 2026-11-10 (research/preregistered/2026-11-10_book_round4.md).

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +13.32 pts/trade, t 4.93; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 762 out-of-sample trades, +13.51 pts/trade net, PF 1.63, t 4.63 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $6206 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 46.2 trades/yr · win 51% · gross +14.51 pts · net +13.51 pts/trade = $270 per NQ / $26.0 per MNQ
- picked blind (average variant): +9054 pts total · walk-forward: +10298 · hindsight best: +14111
- months traded 181/185, positive 109

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 24 | -8 | -155 |
| 2012 | 45 | +62 | +1236 |
| 2013 | 51 | -35 | -704 |
| 2014 | 50 | +283 | +5669 |
| 2015 | 40 | +189 | +3775 |
| 2016 | 55 | +120 | +2402 |
| 2017 | 37 | +80 | +1591 |
| 2018 | 57 | +155 | +3091 |
| 2019 | 63 | +254 | +5073 |
| 2020 | 46 | +1044 | +20873 |
| 2021 | 51 | +1557 | +31134 |
| 2022 | 60 | +1606 | +32118 |
| 2023 | 53 | +912 | +18231 |
| 2024 | 54 | +1460 | +29195 |
| 2025 | 59 | +1656 | +33121 |
| 2026 | 17 | +965 | +19307 |

Years positive: 14/16

## Months

- positive 109/179 (61%), since 2019 58/90 (64%); longest run without a positive month 7

## Controls
Real net +10298 pts; random direction mean +1376, random time mean +3831, random day mean -6002.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +2.35 pts/trade, n 359 |
| era 2019-22 | yes | +20.27 pts/trade, n 220 |
| era 2023-26 | yes | +27.28 pts/trade, n 183 |
| cost × 1.5 | yes | +9469 pts total |
| entry 1 bar late | yes | +9288 pts total, n 720 |
| confirm on ES | yes | +1243 pts total, n 726 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.3 | 4 | 4 | 56 | 24823 | 3.9 | 1739 | 6206 |
| 4 | 14.3 | 23 | 13 | 28 | 21060 | 2.0 | 1475 | 916 |
| 6 | 14.3 | 34 | 14 | 49 | 43701 | 3.4 | 3062 | 1285 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 828 | +13.32 | 1.66 | 4.93 |
| stopk=0.25 | 828 | +8.76 | 1.49 | 4.02 |

_edge_lab run in 0.4 s_
