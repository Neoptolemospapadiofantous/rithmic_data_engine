# First hour: break of the overnight high / low, then a retest that holds (`onh_retest`)

**Why it should work:** Course rule (Patrick Wieland, 'Funded Futures' ch. 10, read 2026-12-01): a first-hour break of the overnight / pre-market extreme on volume traps the other side; the pullback to the broken level is where breakout traders add and late faders give up. Nearest earlier test bb_on (2026-10-17): fail on both sides, pass on the gap side with 127 trades. Pre-registered research/preregistered/2026-12-01_onh_retest.md.

Market NQ · real cost 0.25 pts/contract round trip · 8 variants · data from 2010-07-01 to 2024-12-31

## Verdict: **FAIL at WALK-FORWARD**

| gate | result |
|---|---|
| 1 Screen | pass — best variant (g=1 rr=3 rv=0) net +2.22 pts/trade, t 1.52; single-test t needed for 8 variants ≈ 2.73 |
| 2 Walk-forward | FAIL — 844 out-of-sample trades, +0.24 pts/trade net, PF 1.02, t 0.16 |
| 3 Controls | FAIL — beats random direction in 50%, random time in 44%, random day in 100% of 200 seeds (need 95% on the claimed dir + (time or day)) |
| 4 Robustness | pass — 5/7 checks (need 5, and the latest era positive: yes) |
| 5 Prop fit | FAIL — select_daily_50k: best break-even eval fee $17 (need > $150) |

## Walk-forward (each month uses the variant best over the previous 12 months)

- 51.2 trades/yr · win 30% · gross +0.49 pts · net +0.24 pts/trade = $5 per NQ / $-2.0 per MNQ
- picked blind (average variant): +741 pts total · walk-forward: +204 · hindsight best: +9153
- months traded 140/161, positive 62

| year | trades | net pts | $ per NQ |
|---|---|---|---|
| 2012 | 9 | -28 | -560 |
| 2013 | 87 | +104 | +2087 |
| 2014 | 94 | -75 | -1503 |
| 2015 | 21 | -2 | -35 |
| 2016 | 68 | +138 | +2757 |
| 2017 | 85 | -49 | -975 |
| 2018 | 13 | -110 | -2205 |
| 2019 | 82 | +42 | +832 |
| 2020 | 75 | +305 | +6103 |
| 2021 | 66 | -85 | -1698 |
| 2022 | 76 | -132 | -2641 |
| 2023 | 94 | -99 | -1972 |
| 2024 | 74 | +195 | +3897 |

Years positive: 5/13

## Months

- positive 62/146 (42%), since 2019 31/72 (43%); longest run without a positive month 10

## Controls
Real net +204 pts; random direction mean +181, random time mean +366, random day mean +36.

## Robustness

| check | ok | detail |
|---|---|---|
| era 2010-18 | no | -0.06 pts/trade, n 377 |
| era 2019-22 | yes | +0.43 pts/trade, n 299 |
| era 2023-26 | yes | +0.57 pts/trade, n 168 |
| cost × 1.5 | no | -224 pts total |
| entry 1 bar late | yes | +1437 pts total, n 859 |
| confirm on ES | yes | +141 pts total, n 581 |
| plateau (variants net > 0) | yes | 88% of 8 |

## Prop (select_daily_50k, MNQ at 1.50 pts cost; eval → funded until breach → new eval)

| MNQ | years | evals | passed | payouts | paid $ | payouts/yr | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|---|---|
| 2 | 11.8 | 7 | 0 | 0 | 0 | 0.0 | 0 | 0 |
| 4 | 11.8 | 17 | 2 | 1 | 284 | 0.1 | 24 | 17 |
| 6 | 11.8 | 28 | 3 | 0 | 0 | 0.0 | 0 | 0 |

## Top variants in-sample (all history, for orientation — the verdict uses the walk-forward)

| variant | trades | net pts/trade | PF | t |
|---|---|---|---|---|
| g=1 rr=3 rv=0 | 853 | +2.22 | 1.19 | 1.52 |
| g=0 rr=3 rv=0 | 1721 | +0.79 | 1.07 | 0.83 |
| g=1 rr=2 rv=0 | 853 | +0.98 | 1.09 | 0.84 |
| g=1 rr=3 rv=1.2 | 267 | +2.21 | 1.17 | 0.73 |
| g=0 rr=2 rv=0 | 1721 | +0.31 | 1.03 | 0.39 |
| g=1 rr=2 rv=1.2 | 267 | +1.52 | 1.13 | 0.63 |
| g=0 rr=3 rv=1.2 | 476 | +0.12 | 1.01 | 0.06 |
| g=0 rr=2 rv=1.2 | 476 | -0.19 | 0.98 | -0.12 |

_edge_lab run in 4.6 s_
