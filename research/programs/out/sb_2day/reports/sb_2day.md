# ICT Silver Bullet, 10:00-11:00 and 14:00-15:00, max 2 a day (`sb_2day`)

**Why it should work:** Pre-registered 2026-11-12 (research/preregistered/2026-11-12_silver_bullet_2day.md).

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **FAIL at SCREEN**

| gate | result |
|---|---|
| 1 Screen | FAIL — best variant (g=5) net -1.81 pts/trade, t -2.20; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | FAIL — 835 out-of-sample trades, -6.76 pts/trade net, PF 0.71, t -3.49 |
| 3 Controls | FAIL — beats random direction in 0%, random time in 0%, random day in 0% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | FAIL — 0/7 checks (need 5, and the latest era positive: NO) |
| 5 Prop fit | FAIL — select_daily_50k: best break-even eval fee $0 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 50.6 trades/yr · win 37% · gross -5.76 pts · net -6.76 pts/trade = $-135 per NQ / $-14.5 per MNQ
- picked blind (average variant): -7645 pts total · walk-forward: -5644 · hindsight best: +6247
- months traded 38/185, positive 12

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2012 | 141 | -141 | -2825 |
| 2016 | 61 | -94 | -1871 |
| 2019 | 201 | -61 | -1220 |
| 2020 | 43 | -472 | -9447 |
| 2021 | 47 | -545 | -10898 |
| 2022 | 33 | -842 | -16846 |
| 2024 | 91 | -58 | -1167 |
| 2025 | 147 | -1928 | -38563 |
| 2026 | 71 | -1502 | -30037 |

Years positive: 0/9

## Months

- positive 12/169 (7%), since 2019 10/89 (11%); longest run without a positive month 54

## Controls
Real net -5644 pts; random direction mean -2336, random time mean -428, random day mean -62.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | -1.16 pts/trade, n 202 |
| era 2019-22 | no | -5.93 pts/trade, n 324 |
| era 2023-26 | no | -11.29 pts/trade, n 309 |
| cost × 1.5 | no | -5129 pts total |
| entry 1 bar late | no | -6290 pts total, n 1084 |
| confirm on ES | no | -559 pts total, n 1118 |
| plateau (variants net > 0) | no | 0% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 13.7 | 17 | 0 | 0 | 0 | 0.0 | 0 | 0 |
| 4 | 13.7 | 34 | 1 | 0 | 0 | 0.0 | 0 | 0 |
| 6 | 13.7 | 53 | 2 | 0 | 0 | 0.0 | 0 | 0 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| g=5 | 3195 | -1.81 | 0.89 | -2.20 |
| g=1 | 5247 | -1.89 | 0.90 | -2.64 |

_edge_lab run in 10.7 s_
