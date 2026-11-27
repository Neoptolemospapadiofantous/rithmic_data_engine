# Gap direction set, then a retest of the opening range (`g_nofomc__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). Round-4 stack preregistered 2026-11-10 (research/preregistered/2026-11-10_book_round4.md).

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +8.04 pts/trade, t 4.47; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 1348 out-of-sample trades, +9.08 pts/trade net, PF 1.38, t 4.23 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $2339 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 81.7 trades/yr · win 48% · gross +10.08 pts · net +9.08 pts/trade = $182 per NQ / $17.2 per MNQ
- picked blind (average variant): +11654 pts total · walk-forward: +12243 · hindsight best: +17619
- months traded 159/185, positive 102

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 30 | -94 | -1871 |
| 2012 | 10 | -39 | -772 |
| 2013 | 80 | +34 | +671 |
| 2014 | 94 | +101 | +2011 |
| 2015 | 91 | +380 | +7599 |
| 2016 | 108 | +78 | +1569 |
| 2017 | 65 | -27 | -546 |
| 2018 | 86 | -65 | -1298 |
| 2019 | 108 | +655 | +13093 |
| 2020 | 104 | +1899 | +37981 |
| 2021 | 112 | +2222 | +44440 |
| 2022 | 114 | +2491 | +49819 |
| 2023 | 103 | +1000 | +19993 |
| 2024 | 99 | +2393 | +47852 |
| 2025 | 110 | +839 | +16779 |
| 2026 | 34 | +377 | +7531 |

Years positive: 12/16

## Months

- positive 102/179 (57%), since 2019 66/90 (73%); longest run without a positive month 20

## Controls
Real net +12243 pts; random direction mean +2348, random time mean +4517, random day mean -22713.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +0.65 pts/trade, n 564 |
| era 2019-22 | yes | +16.59 pts/trade, n 438 |
| era 2023-26 | yes | +13.32 pts/trade, n 346 |
| cost × 1.5 | yes | +11650 pts total |
| entry 1 bar late | yes | +10978 pts total, n 1245 |
| confirm on ES | yes | +2354 pts total, n 1239 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.3 | 12 | 6 | 59 | 28072 | 4.1 | 1962 | 2339 |
| 4 | 14.3 | 44 | 19 | 43 | 33764 | 3.0 | 2360 | 767 |
| 6 | 14.3 | 71 | 26 | 42 | 40445 | 2.9 | 2827 | 570 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 1680 | +8.04 | 1.38 | 4.47 |
| stopk=0.25 | 1680 | +5.81 | 1.32 | 3.96 |

_edge_lab run in 0.5 s_
