# S4 day short with an ATR stop (`s4_short_stop`)

**Why it should work:** From the 2026-10-11 intraday search (docs/intraday_search_2026-10-11.md S4): opex pinning unwinds and mid-VIX complacent days drift down intraday once the overnight premium is paid; measured ~$22/MNQ, PF ~1.3, 15/17 years in a one-off program. Pre-registered 2026-11-03 (research/preregistered/2026-11-03_s4_day_short.md). 2026-11-29: same rule with stop = stopk x ATR so a prop account can hold it (preregistered/2026-11-29_s4_short_stop.md).

Market NQ · real cost 0.25 pts/contract round trip · 16 variants · data from 2010-07-01 to 2024-12-31

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (c=0 stopk=0.5) net +10.43 pts/trade, t 3.27; single-test t needed for 16 variants ≈ 2.96 |
| 2 Walk-forward | pass — 415 out-of-sample trades, +10.78 pts/trade net, PF 1.41, t 2.20 |
| 3 Controls | pass — beats random direction in 98%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $1135 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 25.2 trades/yr · win 44% · gross +11.03 pts · net +10.78 pts/trade = $216 per NQ / $19.1 per MNQ
- picked blind (average variant): +3421 pts total · walk-forward: +4474 · hindsight best: +16685
- months traded 145/162, positive 51

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 10 | +45 | +895 |
| 2012 | 39 | -30 | -602 |
| 2013 | 24 | -118 | -2357 |
| 2014 | 8 | -82 | -1634 |
| 2015 | 37 | -37 | -734 |
| 2016 | 22 | -257 | -5133 |
| 2017 | 9 | -25 | -504 |
| 2018 | 32 | +850 | +17008 |
| 2019 | 58 | +682 | +13636 |
| 2020 | 24 | +1049 | +20970 |
| 2021 | 76 | -356 | -7110 |
| 2022 | 13 | +805 | +16092 |
| 2023 | 19 | -391 | -7818 |
| 2024 | 44 | +2338 | +46763 |

Years positive: 6/14

## Months

- positive 51/161 (32%), since 2019 31/72 (43%); longest run without a positive month 13

## Controls
Real net +4474 pts; random direction mean +759, random time mean +2862, random day mean -3956.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +1.92 pts/trade, n 181 |
| era 2019-22 | yes | +12.75 pts/trade, n 171 |
| era 2023-26 | yes | +30.91 pts/trade, n 63 |
| cost × 1.5 | yes | +4516 pts total |
| entry 1 bar late | yes | +5085 pts total, n 399 |
| confirm on ES | yes | +606 pts total, n 332 |
| plateau (variants net > 0) | yes | 100% of 16 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 13.0 | 9 | 3 | 16 | 10213 | 1.2 | 787 | 1135 |
| 4 | 13.0 | 22 | 6 | 15 | 11142 | 1.2 | 859 | 506 |
| 6 | 13.0 | 30 | 7 | 13 | 12050 | 1.0 | 929 | 402 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| c=0 stopk=0.5 | 725 | +10.43 | 1.52 | 3.27 |
| c=0 stopk=0.75 | 725 | +10.11 | 1.46 | 2.96 |
| c=0 stopk=1 | 725 | +8.84 | 1.38 | 2.51 |
| c=0 stopk=0.35 | 725 | +7.67 | 1.42 | 2.69 |
| c=2 stopk=0.5 | 516 | +7.88 | 1.38 | 2.17 |
| c=2 stopk=0.75 | 516 | +7.58 | 1.34 | 1.96 |
| c=2 stopk=1 | 516 | +6.34 | 1.27 | 1.59 |
| c=2 stopk=0.35 | 516 | +6.19 | 1.33 | 1.89 |

_edge_lab run in 1.0 s_
