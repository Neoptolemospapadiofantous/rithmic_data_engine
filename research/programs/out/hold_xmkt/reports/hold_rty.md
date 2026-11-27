# 10:00 hold on RTY (`hold_rty`)

**Why it should work:** Pre-registered 2026-11-12 (research/preregistered/2026-11-12_vol_sizing_breadth_rty_caps.md X).

Market RTY · real cost 0.20 pts/contract round trip · 4 variants · data from 2017-07-10 to 2026-11-10

## Verdict: **FAIL at CONTROLS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (b=0 s=0.25) net +1.00 pts/trade, t 1.21; single-test t needed for 4 variants ≈ 2.50 |
| 2 Walk-forward | pass — 198 out-of-sample trades, +0.83 pts/trade net, PF 1.19, t 0.82 |
| 3 Controls | FAIL — beats random direction in 81%, random time in 97%, random day in 100% of 400 seeds (need 99% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 6/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | n/a — no micro contract for RTY on our prop firm (judged on gates 1–4) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 20.8 trades/yr · win 34% · gross +1.03 pts · net +0.83 pts/trade = $1 per RTY / $-0.9 per 
- picked blind (average variant): +123 pts total · walk-forward: +165 · hindsight best: +928
- months traded 68/100, positive 26

| year | trades | net pts | $ per RTY |
|---|---|---|---|
| 2018 | 11 | +77 | +77 |
| 2019 | 42 | -1 | -1 |
| 2020 | 8 | -28 | -28 |
| 2021 | 21 | -47 | -47 |
| 2022 | 38 | +64 | +64 |
| 2023 | 30 | -43 | -43 |
| 2024 | 4 | -21 | -21 |
| 2025 | 19 | +58 | +58 |
| 2026 | 25 | +106 | +106 |

Years positive: 4/9

## Months

- positive 26/100 (26%), since 2019 23/95 (24%); longest run without a positive month 23

## Controls
Real net +165 pts; random direction mean +21, random time mean +24, random day mean -8.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +7.00 pts/trade, n 11 |
| era 2019-22 | no | -0.11 pts/trade, n 109 |
| era 2023-26 | yes | +1.28 pts/trade, n 78 |
| cost × 1.5 | yes | +179 pts total |
| entry 1 bar late | yes | +300 pts total, n 185 |
| confirm on ES | yes | +1122 pts total, n 357 |
| plateau (variants net > 0) | yes | 75% of 4 |

## Prop (select_daily_50k,  at 1.50 pts cost; eval → funded until breach → new eval)

|  | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| b=0 s=0.25 | 312 | +1.00 | 1.20 | 1.21 |
| b=1 s=0.25 | 312 | +0.47 | 1.11 | 0.63 |
| b=0 s=0.15 | 312 | +0.45 | 1.12 | 0.64 |
| b=1 s=0.15 | 312 | -0.29 | 0.89 | -0.56 |

_edge_lab run in 3.5 s_
