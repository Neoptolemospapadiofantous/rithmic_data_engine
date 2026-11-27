# Thesis exits on Hold the 10:00 momentum to the close (ATR stop, break-even) (`hold_m1_1000__exits`)

Same entries as the idea's walk-forward trades (468), different exits. The hard stop always stays; the thesis
checks run on completed 5-minute bars (15-minute for the trail) and fill at the next bar's open. A rule passes when it
beats the base exit per trade, beats the random-timing twin (a path-blind time exit with the rule's exit rate and
holding times) in ≥ 99 % of 200 seeds (15 rules tested; the mext stop rules face a stop-width twin instead: their own widths shuffled across trades; trail_path a gate-shuffle twin: the runner on the same number of random trades), is better in ≥ 2 of 3 eras including 2023–26, and raises the prop
break-even fee. Base reproduces the walk-forward trades exactly: NO (90 differ).

## Verdict: **FAIL — no exit rule passes**

| | trades | net pts/trade | $/NQ/trade | PF | win | net pts | max drawdown pts |
|---|---|---|---|---|---|---|---|
| base (stop + target + 15:55) | 468 | +18.45 | $369 | 1.94 | 39% | +8635 | 483 |
| vwap: 5m close back through VWAP | 468 | +15.27 | $305 | 2.04 | 35% | +7145 | 440 |
| open: 5m close back through the RTH open | 468 | +18.48 | $370 | 1.94 | 39% | +8648 | 483 |
| stall: < 0.5R in favour after 60 min | 468 | +17.74 | $355 | 1.92 | 37% | +8301 | 698 |
| vwap + stall | 468 | +14.42 | $288 | 1.98 | 35% | +6751 | 707 |
| vwap runner (no target) | 468 | +15.27 | $305 | 2.04 | 35% | +7145 | 440 |
| open runner (no target) | 468 | +18.48 | $370 | 1.94 | 39% | +8648 | 483 |
| 15m trail runner (no target) | 468 | +12.52 | $250 | 1.85 | 46% | +5861 | 895 |
| flow: 5m aggressor delta against ≥ 20 % of its volume | 468 | +17.43 | $349 | 1.88 | 39% | +8158 | 483 |
| mext: stop beyond the morning's opposite extreme | 468 | +24.24 | $485 | 1.91 | 56% | +11344 | 844 |
| mext + vwap + stall | 468 | +14.68 | $294 | 1.88 | 37% | +6869 | 984 |
| trail_reg: 15m trail runner only when the page's regime score ≥ 60 at entry, else base (2026-10-18 feature study, step 4) | 468 | +12.08 | $242 | 1.80 | 46% | +5652 | 628 |
| liq: target = the nearest liquidity pool ≥ 1R beyond entry, 2 ticks before it (else the idea's target) | 468 | +16.19 | $324 | 1.87 | 43% | +7576 | 518 |
| liq_run: the same, no fallback target | 468 | +16.19 | $324 | 1.87 | 43% | +7576 | 518 |
| orbt: target = the nearest ORB 50 % level (09:30–09:44 range high/low ± k × half its width, k = 1, 2) ≥ 1R beyond entry, 2 ticks before it (else the idea's target; 2026-10-18 luxalgo_smc) | 468 | +9.53 | $191 | 1.52 | 45% | +4459 | 460 |
| trail_path: 15m trail runner only when the path at entry is straight (|open − 09:30 open| / RTH range so far ≥ 0.55), else base (2026-10-18 direction_followups) | 468 | +12.57 | $251 | 1.85 | 46% | +5882 | 895 |

## Gates per rule

| rule | thesis exits | timing control | twin mean pts | eras better | latest era | break-even fee | verdict |
|---|---|---|---|---|---|---|---|
| base | — | — | — | — | — | $68326 | — |
| vwap | 252 | 70.5% | +6727 vs +7145 | 0/3 | no | $52336 | FAIL: not better than base |
| open | 2 | 62.0% | +8616 vs +8648 | 2/3 | yes | $26902 | FAIL: timing control |
| stall | 26 | 41.0% | +8355 vs +8301 | 1/3 | no | $12308 | FAIL: not better than base |
| vwap_stall | 257 | 61.0% | +6549 vs +6751 | 1/3 | no | $51357 | FAIL: not better than base |
| vwap_run | 252 | 73.5% | +6698 vs +7145 | 0/3 | no | $52336 | FAIL: not better than base |
| open_run | 2 | 72.5% | +8602 vs +8648 | 2/3 | yes | $26902 | FAIL: timing control |
| trail_run | 308 | 22.5% | +6382 vs +5861 | 0/3 | no | $8688 | FAIL: not better than base |
| flow | 6 | 2.0% | +8578 vs +8158 | 0/3 | no | $12352 | FAIL: not better than base |
| mext | 0 | 62.0% | +11100 vs +11344 | 3/3 | yes | $12382 | FAIL: timing control |
| mext_vwap_stall | 367 | 10.5% | +6934 vs +6869 | 1/3 | no | $21791 | FAIL: not better than base |
| trail_reg | 297 | 12.0% | +6422 vs +5652 | 0/3 | no | $7793 | FAIL: not better than base |
| liq | 0 | 60.0% | +7413 vs +7576 | 0/3 | no | $16344 | FAIL: not better than base |
| liq_run | 0 | 49.5% | +7580 vs +7576 | 0/3 | no | $16344 | FAIL: not better than base |
| orbt | 0 | 1.0% | +5984 vs +4459 | 0/3 | no | $11884 | FAIL: not better than base |
| trail_path | 306 | 66.0% | +5876 vs +5882 | 0/3 | no | $8729 | FAIL: not better than base |

## Prop (select_daily_50k, MNQ at 1.50 pts)

| exit | MNQ | evals | passed | payouts | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|
| base | 2 | 2 | 1 | 39 | 1750 | 12879 |
| base | 4 | 1 | 1 | 58 | 3930 | 57841 |
| base | 6 | 1 | 1 | 63 | 4642 | 68326 |

## Walk-forward over the rules (each month: the rule best over the previous 12 months)

- 427 trades, net +9087 pts (+21.28/trade) vs base in the same months +8649 pts (+20.26/trade)
- months picking each rule: base 4; liq 13; mext 98; mext_vwap_stall 11; open 2; orbt 9; stall 8; trail_run 5; vwap 11; vwap_stall 3;

## Eras (net pts/trade)

| rule | 2010-18 | 2019-22 | 2023-26 |
|---|---|---|---|
| base | +2.24 | +23.59 | +35.30 |
| vwap | +2.01 | +19.48 | +29.03 |
| open | +2.24 | +23.59 | +35.39 |
| stall | +2.64 | +22.13 | +33.80 |
| vwap_stall | +2.26 | +18.38 | +26.98 |
| vwap_run | +2.01 | +19.48 | +29.03 |
| open_run | +2.24 | +23.59 | +35.39 |
| trail_run | +1.39 | +19.57 | +20.68 |
| flow | +2.24 | +23.59 | +31.92 |
| mext | +4.04 | +30.43 | +45.44 |
| mext_vwap_stall | +2.60 | +22.30 | +23.55 |
| trail_reg | +1.37 | +18.73 | +20.05 |
| liq | +1.58 | +18.25 | +33.86 |
| liq_run | +1.58 | +18.25 | +33.86 |
| orbt | +0.35 | +7.90 | +23.48 |
| trail_path | +1.39 | +19.76 | +20.64 |

_edge_lab exits run in 4.0 s_
