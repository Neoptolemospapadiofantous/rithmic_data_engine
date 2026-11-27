# Gap direction set, then a retest of the opening range (`gor_base__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). Fresh-cross filter preregistered 2026-11-10 (research/preregistered/2026-11-10_gap_retest_fresh_cross.md).

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +7.69 pts/trade, t 4.33; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 1356 out-of-sample trades, +8.67 pts/trade net, PF 1.36, t 4.05 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $2565 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 82.2 trades/yr · win 47% · gross +9.67 pts · net +8.67 pts/trade = $173 per NQ / $16.3 per MNQ
- picked blind (average variant): +11331 pts total · walk-forward: +11754 · hindsight best: +17443
- months traded 154/185, positive 96

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 45 | -83 | -1663 |
| 2013 | 80 | +34 | +671 |
| 2014 | 96 | +75 | +1510 |
| 2015 | 93 | +347 | +6937 |
| 2016 | 111 | +116 | +2317 |
| 2017 | 55 | -154 | -3080 |
| 2018 | 81 | -100 | -1999 |
| 2019 | 111 | +670 | +13390 |
| 2020 | 108 | +1946 | +38915 |
| 2021 | 115 | +2211 | +44229 |
| 2022 | 117 | +2441 | +48819 |
| 2023 | 105 | +1122 | +22446 |
| 2024 | 103 | +2390 | +47799 |
| 2025 | 112 | +648 | +12953 |
| 2026 | 24 | +92 | +1843 |

Years positive: 12/15

## Months

- positive 96/179 (54%), since 2019 61/90 (68%); longest run without a positive month 20

## Controls
Real net +11754 pts; random direction mean +2835, random time mean +4065, random day mean -23154.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +0.42 pts/trade, n 561 |
| era 2019-22 | yes | +16.11 pts/trade, n 451 |
| era 2023-26 | yes | +12.36 pts/trade, n 344 |
| cost × 1.5 | yes | +11164 pts total |
| entry 1 bar late | yes | +10390 pts total, n 1254 |
| confirm on ES | yes | +2096 pts total, n 1268 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.3 | 11 | 5 | 60 | 28212 | 4.2 | 1972 | 2565 |
| 4 | 14.3 | 46 | 17 | 42 | 33096 | 2.9 | 2313 | 719 |
| 6 | 14.3 | 80 | 26 | 35 | 33706 | 2.4 | 2356 | 421 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 1721 | +7.69 | 1.36 | 4.33 |
| stopk=0.25 | 1721 | +5.45 | 1.30 | 3.77 |

_edge_lab run in 2.9 s_
