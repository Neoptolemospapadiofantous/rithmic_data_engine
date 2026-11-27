# Gap direction set, then a retest of the opening range (`g_side5_eff_nofomc__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). Round-4 stack preregistered 2026-11-10 (research/preregistered/2026-11-10_book_round4.md).

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +14.31 pts/trade, t 5.21; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 735 out-of-sample trades, +14.24 pts/trade net, PF 1.68, t 4.80 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $9973 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 44.5 trades/yr · win 52% · gross +15.24 pts · net +14.24 pts/trade = $285 per NQ / $27.5 per MNQ
- picked blind (average variant): +9393 pts total · walk-forward: +10469 · hindsight best: +14477
- months traded 180/185, positive 110

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 23 | -4 | -79 |
| 2012 | 43 | +88 | +1768 |
| 2013 | 49 | -22 | -435 |
| 2014 | 50 | +283 | +5669 |
| 2015 | 39 | +154 | +3088 |
| 2016 | 54 | +84 | +1687 |
| 2017 | 34 | +55 | +1097 |
| 2018 | 56 | +159 | +3181 |
| 2019 | 61 | +237 | +4741 |
| 2020 | 45 | +1031 | +20613 |
| 2021 | 49 | +1672 | +33432 |
| 2022 | 58 | +1338 | +26756 |
| 2023 | 51 | +808 | +16156 |
| 2024 | 49 | +1741 | +34824 |
| 2025 | 57 | +1879 | +37572 |
| 2026 | 17 | +965 | +19307 |

Years positive: 14/16

## Months

- positive 110/179 (61%), since 2019 60/90 (67%); longest run without a positive month 8

## Controls
Real net +10469 pts; random direction mean +632, random time mean +3734, random day mean -5479.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +2.30 pts/trade, n 348 |
| era 2019-22 | yes | +20.08 pts/trade, n 213 |
| era 2023-26 | yes | +30.99 pts/trade, n 174 |
| cost × 1.5 | yes | +9981 pts total |
| entry 1 bar late | yes | +9859 pts total, n 716 |
| confirm on ES | yes | +1327 pts total, n 717 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.3 | 3 | 3 | 60 | 29920 | 4.2 | 2096 | 9973 |
| 4 | 14.3 | 18 | 12 | 37 | 28710 | 2.6 | 2011 | 1595 |
| 6 | 14.3 | 29 | 13 | 53 | 50758 | 3.7 | 3556 | 1750 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 800 | +14.31 | 1.73 | 5.21 |
| stopk=0.25 | 800 | +9.41 | 1.54 | 4.24 |

_edge_lab run in 0.4 s_
