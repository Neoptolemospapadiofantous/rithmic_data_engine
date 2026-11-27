# Cascade, live triggers, stop 0.35 ATR, no target (hold to 15:55) (`casc_rr0_s35__full`)

**Why it should work:** Same institutional open flow as strong_open; on days the open is quiet the flow often starts later in the morning (European close, delayed program orders), so re-checking at 10:30-11:30 catches it. Pre-registered 2026-10-16 (research/preregistered/2026-10-16_mega_grid.md). No-target test preregistered 2026-11-10 (research/preregistered/2026-11-10_cascade_no_target.md).

Market NQ · real cost 1.00 pts/contract round trip · 1 variants · data from 2010-07-01 to 2026-11-05

## Verdict: **PASS**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (be=0 k1=0.2 k2=0.35 pr=0 rr=0 stopk=0.35) net +5.02 pts/trade, t 3.03; single-test t needed for 1 variants ≈ 1.96 |
| 2 Walk-forward | pass — 1600 out-of-sample trades, +7.52 pts/trade net, PF 1.27, t 3.07 |
| 3 Controls | pass — beats random direction in 100%, random time in 100%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 7/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | pass — select_daily_50k: best break-even eval fee $597 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 97.0 trades/yr · win 43% · gross +8.52 pts · net +7.52 pts/trade = $150 per NQ / $14.0 per MNQ
- picked blind (average variant): +12649 pts total · walk-forward: +12038 · hindsight best: +12649
- months traded 127/185, positive 74

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2012 | 76 | +52 | +1043 |
| 2013 | 94 | -112 | -2239 |
| 2014 | 120 | -143 | -2861 |
| 2015 | 18 | -100 | -2009 |
| 2016 | 24 | +77 | +1532 |
| 2017 | 123 | +103 | +2059 |
| 2018 | 150 | +1238 | +24767 |
| 2019 | 161 | +238 | +4756 |
| 2020 | 47 | -1040 | -20802 |
| 2021 | 88 | +1128 | +22561 |
| 2022 | 168 | +2998 | +59958 |
| 2023 | 156 | +958 | +19160 |
| 2024 | 160 | +2737 | +54743 |
| 2025 | 158 | +2559 | +51178 |
| 2026 | 57 | +1345 | +26907 |

Years positive: 11/15

## Months

- positive 74/173 (43%), since 2019 48/90 (53%); longest run without a positive month 23

## Controls
Real net +12038 pts; random direction mean +1532, random time mean +6184, random day mean -19229.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | yes | +1.84 pts/trade, n 605 |
| era 2019-22 | yes | +7.16 pts/trade, n 464 |
| era 2023-26 | yes | +14.31 pts/trade, n 531 |
| cost × 1.5 | yes | +11316 pts total |
| entry 1 bar late | yes | +10597 pts total, n 1383 |
| confirm on ES | yes | +1280 pts total, n 1249 |
| plateau (variants net > 0) | yes | 100% of 1 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 13.8 | 22 | 10 | 26 | 13126 | 1.9 | 950 | 597 |
| 4 | 13.8 | 58 | 17 | 18 | 16712 | 1.3 | 1210 | 288 |
| 6 | 13.8 | 70 | 19 | 10 | 10709 | 0.7 | 775 | 153 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| be=0 k1=0.2 k2=0.35 pr=0 rr=0 stopk=0.35 | 2503 | +5.02 | 1.22 | 3.03 |

_edge_lab run in 0.4 s_
