# 10:00 hold, managed (hold_trail) (`hold_trail`)

**Why it should work:** Pre-registered 2026-11-12 (research/preregistered/2026-11-12_manage_the_hold.md M2).

Market NQ · real cost 1.00 pts/contract round trip · 6 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (s=0.25 tr=3) net +17.95 pts/trade, t 5.02; single-test t needed for 6 variants ≈ 2.64 |
| 2 Walk-forward | pass — 481 out-of-sample trades, +18.75 pts/trade net, PF 2.32, t 5.10 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 400 seeds (need 99% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $35977 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 29.2 trades/yr · win 39% · gross +19.75 pts · net +18.75 pts/trade = $375 per NQ / $36.5 per MNQ
- picked blind (average variant): +7053 pts total · walk-forward: +9018 · hindsight best: +14004
- months traded 178/184, positive 92

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 11 | -7 | -140 |
| 2012 | 18 | +61 | +1222 |
| 2013 | 29 | +28 | +558 |
| 2014 | 29 | +41 | +826 |
| 2015 | 31 | +3 | +51 |
| 2016 | 38 | +73 | +1457 |
| 2017 | 15 | +3 | +54 |
| 2018 | 32 | +225 | +4506 |
| 2019 | 39 | +422 | +8443 |
| 2020 | 27 | +586 | +11711 |
| 2021 | 32 | +1338 | +26764 |
| 2022 | 39 | +1303 | +26062 |
| 2023 | 27 | +1019 | +20386 |
| 2024 | 40 | +1247 | +24947 |
| 2025 | 37 | +1099 | +21970 |
| 2026 | 37 | +1577 | +31536 |

Years positive: 15/16

## Months

- positive 92/183 (50%), since 2019 56/95 (59%); longest run without a positive month 11

## Controls
Real net +9018 pts; random direction mean +1639, random time mean +1160, random day mean +30.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +2.10 pts/trade, n 203 |
| era 2019-22 | yes | +26.64 pts/trade, n 137 |
| era 2023-26 | yes | +35.05 pts/trade, n 141 |
| cost × 1.5 | yes | +8761 pts total |
| entry 1 bar late | yes | +6064 pts total, n 446 |
| confirm on ES | yes | +877 pts total, n 366 |
| plateau (variants net > 0) | yes | 100% of 6 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.7 | 2 | 1 | 44 | 27552 | 3.0 | 1872 | 13776 |
| 4 | 14.7 | 2 | 2 | 57 | 53616 | 3.9 | 3643 | 26808 |
| 6 | 14.7 | 2 | 2 | 69 | 71954 | 4.7 | 4889 | 35977 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| s=0.25 tr=3 | 519 | +17.95 | 2.29 | 5.02 |
| s=0.25 tr=2 | 519 | +17.56 | 2.27 | 5.03 |
| s=0.25 tr=1 | 519 | +14.42 | 2.06 | 4.90 |
| s=0.15 tr=3 | 519 | +12.41 | 2.39 | 4.44 |
| s=0.15 tr=2 | 519 | +10.31 | 2.17 | 4.18 |
| s=0.15 tr=1 | 519 | +8.92 | 2.04 | 4.40 |

_edge_lab run in 4.9 s_
