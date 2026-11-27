# Gap direction set, then a retest of the opening range — on the gap side 5 min before entry (`gor_side5__full`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). Fresh-cross filter preregistered 2026-11-10 (research/preregistered/2026-11-10_gap_retest_fresh_cross.md).

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +8.39 pts/trade, t 4.60; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 1352 out-of-sample trades, +9.15 pts/trade net, PF 1.39, t 4.34 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $2347 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 81.9 trades/yr · win 48% · gross +10.15 pts · net +9.15 pts/trade = $183 per NQ / $17.3 per MNQ
- picked blind (average variant): +11600 pts total · walk-forward: +12370 · hindsight best: +17854
- months traded 165/185, positive 99

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 54 | +48 | +958 |
| 2012 | 53 | -204 | -4088 |
| 2013 | 75 | +3 | +51 |
| 2014 | 95 | +226 | +4513 |
| 2015 | 86 | +262 | +5237 |
| 2016 | 106 | +154 | +3080 |
| 2017 | 43 | -7 | -143 |
| 2018 | 85 | +34 | +676 |
| 2019 | 104 | +799 | +15985 |
| 2020 | 103 | +1535 | +30693 |
| 2021 | 108 | +1982 | +39649 |
| 2022 | 110 | +2423 | +48463 |
| 2023 | 100 | +1460 | +29208 |
| 2024 | 95 | +2563 | +51258 |
| 2025 | 103 | +454 | +9090 |
| 2026 | 32 | +638 | +12767 |

Years positive: 14/16

## Months

- positive 99/179 (55%), since 2019 63/90 (70%); longest run without a positive month 15

## Controls
Real net +12370 pts; random direction mean +1833, random time mean +4506, random day mean -20974.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +0.86 pts/trade, n 597 |
| era 2019-22 | yes | +15.86 pts/trade, n 425 |
| era 2023-26 | yes | +15.50 pts/trade, n 330 |
| cost × 1.5 | yes | +11830 pts total |
| entry 1 bar late | yes | +12181 pts total, n 1193 |
| confirm on ES | yes | +1803 pts total, n 1168 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.3 | 10 | 8 | 52 | 23472 | 3.6 | 1641 | 2347 |
| 4 | 14.3 | 45 | 19 | 53 | 36187 | 3.7 | 2530 | 804 |
| 6 | 14.3 | 74 | 24 | 44 | 36654 | 3.1 | 2562 | 495 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 1615 | +8.39 | 1.40 | 4.60 |
| stopk=0.25 | 1615 | +5.98 | 1.33 | 4.01 |

_edge_lab run in 0.5 s_
