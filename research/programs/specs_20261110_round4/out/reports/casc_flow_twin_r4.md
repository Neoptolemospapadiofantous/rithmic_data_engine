# Strong-open cascade: 09:50, then 10:30/11:00/11:30 (one trade a day) — order-flow days only (twin) (`casc_flow_twin_r4`)

**Why it should work:** Same institutional open flow as strong_open; on days the open is quiet the flow often starts later in the morning (European close, delayed program orders), so re-checking at 10:30-11:30 catches it. D twin, pre-registered 2026-10-17.

Market NQ · real cost 1.00 pts/contract round trip · 54 variants · data from 2023-03-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (k1=0.2 k2=0.35 rr=3 stopk=0.25) net +18.74 pts/trade, t 3.84; single-test t needed for 54 variants ≈ 3.31 |
| 2 Walk-forward | pass — 442 out-of-sample trades, +14.87 pts/trade net, PF 1.36, t 2.66 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 4/5 checks (need 4, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $806 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 6 months)

- 126.3 trades/yr · win 45% · gross +15.87 pts · net +14.87 pts/trade = $297 per NQ / $28.7 per MNQ
- picked blind (average variant): +5504 pts total · walk-forward: +6571 · hindsight best: +17333
- months traded 38/39, positive 22

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2023 | 58 | +137 | +2738 |
| 2024 | 167 | +3924 | +78488 |
| 2025 | 171 | +1628 | +32563 |
| 2026 | 46 | +881 | +17624 |

Years positive: 4/4

## Months

- positive 22/34 (65%), since 2019 22/34 (65%); longest run without a positive month 3

## Controls
Real net +6571 pts; random direction mean +1224, random time mean +2085, random day mean -8602.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | no trades |
| era 2019-22 | no | no trades |
| era 2023-26 | yes | +14.87 pts/trade, n 442 |
| cost × 1.5 | yes | +6350 pts total |
| entry 1 bar late | yes | +4625 pts total, n 432 |
| confirm on ES | no | +0 pts total, n 0 |
| plateau (variants net > 0) | yes | 100% of 54 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 2.6 | 9 | 6 | 14 | 7252 | 5.4 | 2803 | 806 |
| 4 | 2.6 | 32 | 11 | 19 | 15698 | 7.3 | 6067 | 491 |
| 6 | 2.6 | 47 | 16 | 24 | 25651 | 9.3 | 9914 | 546 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| k1=0.2 k2=0.35 rr=3 stopk=0.25 | 504 | +18.74 | 1.52 | 3.84 |
| k1=0.2 k2=0.25 rr=3 stopk=0.25 | 593 | +15.15 | 1.42 | 3.45 |
| k1=0.2 k2=0.35 rr=2 stopk=0.35 | 504 | +17.11 | 1.42 | 3.32 |
| k1=0.25 k2=0.25 rr=3 stopk=0.25 | 574 | +14.46 | 1.40 | 3.26 |
| k1=0.2 k2=0.3 rr=3 stopk=0.25 | 550 | +15.05 | 1.41 | 3.26 |
| k1=0.25 k2=0.35 rr=3 stopk=0.25 | 476 | +17.13 | 1.47 | 3.43 |
| k1=0.2 k2=0.25 rr=2 stopk=0.35 | 593 | +13.54 | 1.32 | 2.88 |
| k1=0.25 k2=0.35 rr=2 stopk=0.35 | 476 | +16.70 | 1.41 | 3.17 |

_edge_lab run in 0.1 s_
