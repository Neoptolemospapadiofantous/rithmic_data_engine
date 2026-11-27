# Strong-open cascade: 09:50, then 10:30/11:00/11:30 (one trade a day) — cumulative delta agrees (`casc_flow_r4`)

**Why it should work:** Same institutional open flow as strong_open; on days the open is quiet the flow often starts later in the morning (European close, delayed program orders), so re-checking at 10:30-11:30 catches it. D: aggressor delta must agree, pre-registered 2026-10-17.

Market NQ · real cost 1.00 pts/contract round trip · 54 variants · data from 2023-03-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (k1=0.2 k2=0.35 rr=3 stopk=0.25) net +19.12 pts/trade, t 3.81; single-test t needed for 54 variants ≈ 3.31 |
| 2 Walk-forward | pass — 400 out-of-sample trades, +19.00 pts/trade net, PF 1.49, t 3.30 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 4/5 checks (need 4, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $2117 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 6 months)

- 114.3 trades/yr · win 47% · gross +20.00 pts · net +19.00 pts/trade = $380 per NQ / $37.0 per MNQ
- picked blind (average variant): +5437 pts total · walk-forward: +7600 · hindsight best: +16358
- months traded 38/39, positive 20

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2023 | 43 | +274 | +5473 |
| 2024 | 154 | +3957 | +79150 |
| 2025 | 164 | +2222 | +44430 |
| 2026 | 39 | +1147 | +22942 |

Years positive: 4/4

## Months

- positive 20/34 (59%), since 2019 20/34 (59%); longest run without a positive month 3

## Controls
Real net +7600 pts; random direction mean +1497, random time mean +2483, random day mean -5790.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | no trades |
| era 2019-22 | no | no trades |
| era 2023-26 | yes | +19.00 pts/trade, n 400 |
| cost × 1.5 | yes | +7400 pts total |
| entry 1 bar late | yes | +5752 pts total, n 385 |
| confirm on ES | no | +0 pts total, n 0 |
| plateau (variants net > 0) | yes | 100% of 54 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 2.6 | 5 | 5 | 20 | 10584 | 7.7 | 4091 | 2117 |
| 4 | 2.6 | 20 | 11 | 16 | 11852 | 6.2 | 4581 | 593 |
| 6 | 2.6 | 32 | 13 | 18 | 17904 | 7.0 | 6920 | 560 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| k1=0.2 k2=0.35 rr=3 stopk=0.25 | 470 | +19.12 | 1.54 | 3.81 |
| k1=0.2 k2=0.3 rr=3 stopk=0.25 | 508 | +16.43 | 1.46 | 3.44 |
| k1=0.2 k2=0.25 rr=3 stopk=0.25 | 544 | +15.04 | 1.42 | 3.30 |
| k1=0.2 k2=0.35 rr=2 stopk=0.35 | 470 | +17.39 | 1.43 | 3.29 |
| k1=0.25 k2=0.35 rr=3 stopk=0.25 | 441 | +17.90 | 1.51 | 3.46 |
| k1=0.2 k2=0.25 rr=2 stopk=0.35 | 544 | +14.44 | 1.35 | 2.96 |
| k1=0.25 k2=0.35 rr=2 stopk=0.35 | 441 | +17.67 | 1.45 | 3.26 |
| k1=0.2 k2=0.3 rr=2 stopk=0.35 | 508 | +14.99 | 1.36 | 2.95 |

_edge_lab run in 1.1 s_
