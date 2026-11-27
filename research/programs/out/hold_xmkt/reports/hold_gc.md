# 10:00 hold on GC (`hold_gc`)

**Why it should work:** Pre-registered 2026-11-12 (research/preregistered/2026-11-12_vol_sizing_breadth_rty_caps.md X).

Market GC · real cost 0.10 pts/contract round trip · 4 variants · data from 2010-07-01 to 2026-11-09

## Verdict: **FAIL at SCREEN**

| gate | result |
|---|---|
| 1 Screen | FAIL — best variant (none with ≥100 trades) net —; single-test t needed for 4 variants ≈ 2.50 |
| 2 Walk-forward | FAIL — 0 out-of-sample trades, +0.00 pts/trade net, PF 0.00, t 0.00 |
| 3 Controls | FAIL — beats random direction in 0%, random time in 0%, random day in 0% of 400 seeds (need 99% on the claimed dir + (time or day)) |
| 4 Robustness | FAIL — 1/4 checks (need 3, and the latest era positive: NO) |
| 5 Prop fit | n/a — no micro contract for GC on our prop firm (judged on gates 1–4) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 0.0 trades/yr · win 0% · gross +0.00 pts · net +0.00 pts/trade = $0 per GC / $-3.0 per 
- picked blind (average variant): +0 pts total · walk-forward: +0 · hindsight best: +0
- months traded 0/0, positive 0

| year | trades | net pts | $ per GC |
|---|---|---|---|

Years positive: 0/0

## Months

- positive 0/0 (0%), since 2019 0/0 (0%); longest run without a positive month 0

## Controls
Real net +0 pts; random direction mean +0, random time mean +0, random day mean +0.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | no trades |
| era 2019-22 | no | no trades |
| era 2023-26 | no | no trades |
| cost × 1.5 | no | +0 pts total |
| entry 1 bar late | no | +0 pts total, n 0 |
| confirm on ES | yes | +1122 pts total, n 357 |
| plateau (variants net > 0) | no | 0% of 0 |

## Prop (select_daily_50k,  at 1.50 pts cost; eval → funded until breach → new eval)

|  | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| b=0 s=0.15 | 0 | +0.00 | 0.00 | 0.00 |
| b=0 s=0.25 | 0 | +0.00 | 0.00 | 0.00 |
| b=1 s=0.15 | 0 | +0.00 | 0.00 | 0.00 |
| b=1 s=0.25 | 0 | +0.00 | 0.00 | 0.00 |

_edge_lab run in 0.2 s_
