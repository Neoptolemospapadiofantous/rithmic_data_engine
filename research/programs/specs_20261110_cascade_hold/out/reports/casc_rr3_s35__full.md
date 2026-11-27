# Cascade, live triggers, stop 0.35 ATR, target 3R (`casc_rr3_s35__full`)

**Why it should work:** Same institutional open flow as strong_open; on days the open is quiet the flow often starts later in the morning (European close, delayed program orders), so re-checking at 10:30-11:30 catches it. Pre-registered 2026-10-16 (research/preregistered/2026-10-16_mega_grid.md). No-target test preregistered 2026-11-10 (research/preregistered/2026-11-10_cascade_no_target.md).

Market NQ · real cost 1.00 pts/contract round trip · 1 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (be=0 k1=0.2 k2=0.35 pr=0 rr=3 stopk=0.35) net +4.61 pts/trade, t 3.00; single-test t needed for 1 variants ≈ 1.96 |
| 2 Walk-forward | pass — 1660 out-of-sample trades, +6.57 pts/trade net, PF 1.24, t 3.01 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $520 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 100.6 trades/yr · win 44% · gross +7.57 pts · net +6.57 pts/trade = $131 per NQ / $12.1 per MNQ
- picked blind (average variant): +11587 pts total · walk-forward: +10903 · hindsight best: +11587
- months traded 132/185, positive 74

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 48 | -40 | -799 |
| 2012 | 102 | +103 | +2060 |
| 2013 | 94 | -129 | -2574 |
| 2014 | 120 | -162 | -3232 |
| 2015 | 18 | -100 | -2009 |
| 2017 | 123 | +41 | +818 |
| 2018 | 150 | +1137 | +22731 |
| 2019 | 161 | +424 | +8474 |
| 2020 | 47 | -1237 | -24748 |
| 2021 | 98 | +1376 | +27524 |
| 2022 | 168 | +2510 | +50201 |
| 2023 | 156 | +867 | +17348 |
| 2024 | 160 | +3466 | +69316 |
| 2025 | 158 | +1272 | +25445 |
| 2026 | 57 | +1375 | +27498 |

Years positive: 10/15

## Months

- positive 74/177 (42%), since 2019 48/90 (53%); longest run without a positive month 25

## Controls
Real net +10903 pts; random direction mean +345, random time mean +4935, random day mean -19448.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +1.30 pts/trade, n 655 |
| era 2019-22 | yes | +6.48 pts/trade, n 474 |
| era 2023-26 | yes | +13.15 pts/trade, n 531 |
| cost × 1.5 | yes | +10369 pts total |
| entry 1 bar late | yes | +8862 pts total, n 1396 |
| confirm on ES | yes | +1514 pts total, n 1270 |
| plateau (variants net > 0) | yes | 100% of 1 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.1 | 24 | 12 | 24 | 12491 | 1.7 | 884 | 520 |
| 4 | 14.1 | 71 | 20 | 39 | 26411 | 2.8 | 1869 | 372 |
| 6 | 14.1 | 102 | 29 | 30 | 27302 | 2.1 | 1932 | 268 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| be=0 k1=0.2 k2=0.35 pr=0 rr=3 stopk=0.35 | 2503 | +4.61 | 1.20 | 3.00 |

_edge_lab run in 0.5 s_
