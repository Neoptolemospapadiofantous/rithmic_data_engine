# Weak close → buy the next open, hold to 15:55 (`pad_weak`)

**Why it should work:** A weak close forces de-risking (vol-targeting funds, margin, stops); dealers and dip buyers absorb it and the next session mean-reverts, most in fearful (high VIX) regimes where forced selling overshoots.

Market NQ · real cost 1.00 pts/contract round trip · 1 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (v=20 x=0.3) net +32.52 pts/trade, t 3.21; single-test t needed for 1 variants ≈ 1.96 |
| 2 Walk-forward | pass — 308 out-of-sample trades, +29.72 pts/trade net, PF 1.59, t 2.50 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $397 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 18.7 trades/yr · win 59% · gross +30.72 pts · net +29.72 pts/trade = $594 per NQ / $58.4 per MNQ
- picked blind (average variant): +12700 pts total · walk-forward: +9152 · hindsight best: +12700
- months traded 135/185, positive 51

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2011 | 29 | -39 | -775 |
| 2012 | 16 | +130 | +2605 |
| 2015 | 7 | +392 | +7835 |
| 2016 | 18 | +319 | +6385 |
| 2018 | 15 | +280 | +5605 |
| 2019 | 4 | +238 | +4750 |
| 2020 | 51 | +2028 | +40565 |
| 2021 | 34 | +508 | +10150 |
| 2022 | 73 | -612 | -12250 |
| 2023 | 19 | -55 | -1100 |
| 2024 | 6 | -422 | -8430 |
| 2025 | 18 | +4200 | +83990 |
| 2026 | 18 | +2186 | +43715 |

Years positive: 9/13

## Months

- positive 51/184 (28%), since 2019 32/95 (34%); longest run without a positive month 25

## Controls
Real net +9152 pts; random direction mean -267, random time mean +6787, random day mean -5839.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +12.74 pts/trade, n 85 |
| era 2019-22 | yes | +13.34 pts/trade, n 162 |
| era 2023-26 | yes | +96.86 pts/trade, n 61 |
| cost × 1.5 | yes | +8866 pts total |
| entry 1 bar late | yes | +7788 pts total, n 279 |
| confirm on ES | yes | +2385 pts total, n 325 |
| plateau (variants net > 0) | yes | 100% of 1 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 14.8 | 12 | 4 | 8 | 4225 | 0.5 | 286 | 352 |
| 4 | 14.8 | 28 | 8 | 14 | 11112 | 0.9 | 752 | 397 |
| 6 | 14.8 | 39 | 9 | 7 | 5443 | 0.5 | 369 | 140 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| v=20 x=0.3 | 391 | +32.52 | 1.71 | 3.21 |

_edge_lab run in 0.1 s_
