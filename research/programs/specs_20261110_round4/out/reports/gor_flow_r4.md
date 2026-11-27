# Gap direction set, then a retest of the opening range — cumulative delta agrees (`gor_flow_r4`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). D: aggressor delta must agree, pre-registered 2026-10-17.

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2023-03-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +17.18 pts/trade, t 2.39; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 217 out-of-sample trades, +14.82 pts/trade net, PF 1.35, t 1.91 |
| 3 Controls | pass — beats random direction in 97%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 4/5 checks (need 4, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $2205 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 6 months)

- 62.0 trades/yr · win 49% · gross +15.82 pts · net +14.82 pts/trade = $296 per NQ / $28.6 per MNQ
- picked blind (average variant): +3228 pts total · walk-forward: +3215 · hindsight best: +5622
- months traded 33/39, positive 19

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2023 | 26 | +651 | +13021 |
| 2024 | 90 | +2038 | +40768 |
| 2025 | 93 | +589 | +11788 |
| 2026 | 8 | -64 | -1278 |

Years positive: 3/4

## Months

- positive 19/34 (56%), since 2019 19/34 (56%); longest run without a positive month 6

## Controls
Real net +3215 pts; random direction mean +573, random time mean +1101, random day mean -6351.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | no trades |
| era 2019-22 | no | no trades |
| era 2023-26 | yes | +14.82 pts/trade, n 217 |
| cost × 1.5 | yes | +3106 pts total |
| entry 1 bar late | yes | +2722 pts total, n 223 |
| confirm on ES | no | +0 pts total, n 0 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 2.6 | 3 | 2 | 12 | 6616 | 4.7 | 2589 | 2205 |
| 4 | 2.6 | 16 | 5 | 10 | 7831 | 3.9 | 3064 | 489 |
| 6 | 2.6 | 19 | 7 | 11 | 11470 | 4.3 | 4488 | 604 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 266 | +17.18 | 1.40 | 2.39 |
| stopk=0.25 | 266 | +10.71 | 1.29 | 1.81 |

_edge_lab run in 0.1 s_
