# Gap direction set, then a retest of the opening range — complement: wrong side 5 min before entry (`gor_side5_not__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). Fresh-cross filter preregistered 2026-11-10 (research/preregistered/2026-11-10_gap_retest_fresh_cross.md).

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **FAIL at SCREEN**

| gate | result |
|---|---|
| 1 Screen | FAIL — best variant (stopk=0.25) net -3.33 pts/trade, t -1.15; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | FAIL — 147 out-of-sample trades, -8.06 pts/trade net, PF 0.77, t -1.22 |
| 3 Controls | FAIL — beats random direction in 6%, random time in 16%, random day in 6% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | FAIL — 1/7 checks (need 5, and the latest era positive: NO) |
| 5 Prop fit | FAIL — select_daily_50k: best break-even eval fee $55 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 8.9 trades/yr · win 35% · gross -7.06 pts · net -8.06 pts/trade = $-161 per NQ / $-17.1 per MNQ
- picked blind (average variant): -1733 pts total · walk-forward: -1184 · hindsight best: +805
- months traded 61/183, positive 21

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 7 | -92 | -1836 |
| 2013 | 2 | -20 | -406 |
| 2015 | 23 | -49 | -975 |
| 2016 | 3 | -1 | -25 |
| 2017 | 12 | -46 | -918 |
| 2019 | 5 | +10 | +206 |
| 2020 | 15 | -175 | -3495 |
| 2021 | 18 | +138 | +2759 |
| 2022 | 19 | -443 | -8863 |
| 2023 | 6 | -167 | -3349 |
| 2024 | 28 | +56 | +1121 |
| 2025 | 9 | -395 | -7906 |

Years positive: 3/12

## Months

- positive 21/169 (12%), since 2019 15/82 (18%); longest run without a positive month 43

## Controls
Real net -1184 pts; random direction mean +397, random time mean -778, random day mean +278.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | -4.43 pts/trade, n 47 |
| era 2019-22 | no | -8.24 pts/trade, n 57 |
| era 2023-26 | no | -11.78 pts/trade, n 43 |
| cost × 1.5 | no | -1024 pts total |
| entry 1 bar late | no | -1761 pts total, n 152 |
| confirm on ES | yes | +245 pts total, n 204 |
| plateau (variants net > 0) | no | 0% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 13.6 | 6 | 1 | 0 | 0 | 0.0 | 0 | 0 |
| 4 | 13.6 | 13 | 1 | 1 | 522 | 0.1 | 38 | 40 |
| 6 | 13.6 | 19 | 1 | 1 | 1046 | 0.1 | 77 | 55 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.25 | 425 | -3.33 | 0.85 | -1.15 |
| stopk=0.35 | 425 | -4.92 | 0.83 | -1.40 |

_edge_lab run in 0.3 s_
