# Cascade, live triggers, stop 0.2 ATR, target 3R (`casc_rr3_s20__full`)

**Why it should work:** Same institutional open flow as strong_open; on days the open is quiet the flow often starts later in the morning (European close, delayed program orders), so re-checking at 10:30-11:30 catches it. Pre-registered 2026-10-16 (research/preregistered/2026-10-16_mega_grid.md). No-target test preregistered 2026-11-10 (research/preregistered/2026-11-10_cascade_no_target.md).

Market NQ · real cost 1.00 pts/contract round trip · 1 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (be=0 k1=0.2 k2=0.35 pr=0 rr=3 stopk=0.2) net +4.59 pts/trade, t 3.98; single-test t needed for 1 variants ≈ 1.96 |
| 2 Walk-forward | pass — 1850 out-of-sample trades, +6.18 pts/trade net, PF 1.31, t 4.07 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $2254 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 112.1 trades/yr · win 36% · gross +7.18 pts · net +6.18 pts/trade = $124 per NQ / $11.4 per MNQ
- picked blind (average variant): +11413 pts total · walk-forward: +11424 · hindsight best: +11413
- months traded 146/185, positive 89

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 64 | -53 | -1053 |
| 2012 | 78 | +179 | +3584 |
| 2013 | 164 | +24 | +472 |
| 2014 | 40 | -113 | -2261 |
| 2016 | 137 | +54 | +1082 |
| 2017 | 123 | +117 | +2341 |
| 2018 | 150 | +611 | +12229 |
| 2019 | 161 | +505 | +10096 |
| 2020 | 111 | -550 | -10997 |
| 2021 | 123 | +1770 | +35401 |
| 2022 | 168 | +1660 | +33205 |
| 2023 | 156 | +605 | +12095 |
| 2024 | 160 | +3213 | +64267 |
| 2025 | 158 | +2694 | +53875 |
| 2026 | 57 | +707 | +14141 |

Years positive: 12/15

## Months

- positive 89/179 (50%), since 2019 55/90 (61%); longest run without a positive month 23

## Controls
Real net +11424 pts; random direction mean +1882, random time mean +4593, random day mean -25499.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +1.08 pts/trade, n 756 |
| era 2019-22 | yes | +6.01 pts/trade, n 563 |
| era 2023-26 | yes | +13.59 pts/trade, n 531 |
| cost × 1.5 | yes | +10177 pts total |
| entry 1 bar late | yes | +10714 pts total, n 1645 |
| confirm on ES | yes | +1474 pts total, n 1363 |
| plateau (variants net > 0) | yes | 100% of 1 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.3 | 10 | 6 | 47 | 22545 | 3.3 | 1575 | 2254 |
| 4 | 14.3 | 45 | 22 | 43 | 29286 | 3.0 | 2045 | 651 |
| 6 | 14.3 | 79 | 29 | 37 | 33338 | 2.6 | 2328 | 422 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| be=0 k1=0.2 k2=0.35 pr=0 rr=3 stopk=0.2 | 2503 | +4.59 | 1.27 | 3.98 |

_edge_lab run in 0.4 s_
