# Gap direction set, then a retest of the opening range — order-flow days only (twin) (`gor_flow_twin_r4`)

**Why it should work:** The overnight gap is repositioning that tends to continue into the cash session (gap-agree cascade). The 15-minute opening range edge holds on the retest. Pre-registered 2026-10-17 (research/preregistered/2026-10-17_direction_sources.md). D twin, pre-registered 2026-10-17.

Market NQ · real cost 1.00 pts/contract round trip · 2 variants · data from 2023-03-01 to 2026-11-05

## Verdict: **FAIL at CONTROLS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (stopk=0.35) net +15.26 pts/trade, t 2.33; single-test t needed for 2 variants ≈ 2.24 |
| 2 Walk-forward | pass — 256 out-of-sample trades, +12.74 pts/trade net, PF 1.29, t 1.72 |
| 3 Controls | FAIL — beats random direction in 94%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 4/5 checks (need 4, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $1249 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 6 months)

- 73.1 trades/yr · win 47% · gross +13.74 pts · net +12.74 pts/trade = $255 per NQ / $24.5 per MNQ
- picked blind (average variant): +3545 pts total · walk-forward: +3260 · hindsight best: +5843
- months traded 33/39, positive 19

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2023 | 29 | +652 | +13040 |
| 2024 | 103 | +2390 | +47799 |
| 2025 | 112 | +459 | +9183 |
| 2026 | 12 | -241 | -4817 |

Years positive: 3/4

## Months

- positive 19/34 (56%), since 2019 19/34 (56%); longest run without a positive month 4

## Controls
Real net +3260 pts; random direction mean +515, random time mean +830, random day mean -8712.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | no trades |
| era 2019-22 | no | no trades |
| era 2023-26 | yes | +12.74 pts/trade, n 256 |
| cost × 1.5 | yes | +3272 pts total |
| entry 1 bar late | yes | +3096 pts total, n 266 |
| confirm on ES | no | +0 pts total, n 0 |
| plateau (variants net > 0) | yes | 100% of 2 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 2.6 | 7 | 2 | 17 | 8742 | 6.7 | 3421 | 1249 |
| 4 | 2.6 | 22 | 5 | 8 | 6065 | 3.1 | 2373 | 276 |
| 6 | 2.6 | 41 | 7 | 6 | 7500 | 2.3 | 2935 | 183 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| stopk=0.35 | 331 | +15.26 | 1.35 | 2.33 |
| stopk=0.25 | 331 | +9.81 | 1.27 | 1.85 |

_edge_lab run in 0.1 s_
