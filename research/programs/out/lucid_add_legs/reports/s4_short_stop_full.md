# S4 day short with an ATR stop (`s4_short_stop_full`)

**Why it should work:** From the 2026-10-11 intraday search (docs/intraday_search_2026-10-11.md S4): opex pinning unwinds and mid-VIX complacent days drift down intraday once the overnight premium is paid; measured ~$22/MNQ, PF ~1.3, 15/17 years in a one-off program. Pre-registered 2026-11-03 (research/preregistered/2026-11-03_s4_day_short.md). 2026-11-29: same rule with stop = stopk x ATR so a prop account can hold it (preregistered/2026-11-29_s4_short_stop.md).

Market NQ · real cost 0.25 pts/contract round trip · 16 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (c=0 stopk=0.75) net +13.12 pts/trade, t 2.96; single-test t needed for 16 variants ≈ 2.96 |
| 2 Walk-forward | pass — 593 out-of-sample trades, +13.78 pts/trade net, PF 1.35, t 2.26 |
| 3 Controls | pass — beats random direction in 97%, random time in 99%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $1148 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 35.9 trades/yr · win 44% · gross +14.03 pts · net +13.78 pts/trade = $276 per NQ / $25.1 per MNQ
- picked blind (average variant): +6123 pts total · walk-forward: +8173 · hindsight best: +27180
- months traded 167/184, positive 62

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
| 2025 | 96 | +3395 | +67909 |
| 2026 | 82 | +304 | +6085 |

Years positive: 8/16

## Months

- positive 62/183 (34%), since 2019 42/94 (45%); longest run without a positive month 13

## Controls
Real net +8173 pts; random direction mean +2651, random time mean +5322, random day mean -7118.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +1.92 pts/trade, n 181 |
| era 2019-22 | yes | +12.75 pts/trade, n 171 |
| era 2023-26 | yes | +23.43 pts/trade, n 241 |
| cost × 1.5 | yes | +8193 pts total |
| entry 1 bar late | yes | +8497 pts total, n 577 |
| confirm on ES | yes | +869 pts total, n 482 |
| plateau (variants net > 0) | yes | 100% of 16 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.8 | 15 | 4 | 23 | 17214 | 1.6 | 1167 | 1148 |
| 4 | 14.8 | 44 | 9 | 15 | 11142 | 1.0 | 755 | 253 |
| 6 | 14.8 | 54 | 9 | 15 | 14550 | 1.0 | 986 | 269 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| c=0 stopk=0.75 | 903 | +13.12 | 1.41 | 2.96 |
| c=0 stopk=0.5 | 903 | +12.77 | 1.42 | 3.03 |
| c=0 stopk=1 | 903 | +11.82 | 1.35 | 2.62 |
| c=0 stopk=0.35 | 903 | +10.96 | 1.40 | 2.81 |
| c=2 stopk=0.75 | 684 | +10.82 | 1.31 | 2.14 |
| c=2 stopk=0.5 | 684 | +10.64 | 1.32 | 2.21 |
| c=2 stopk=1 | 684 | +9.53 | 1.27 | 1.85 |
| c=2 stopk=0.35 | 684 | +9.49 | 1.32 | 2.14 |

_edge_lab run in 1.3 s_
