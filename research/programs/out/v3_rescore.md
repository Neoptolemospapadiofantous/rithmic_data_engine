# Readiness v3 (PROPOSAL) vs v2 — side-by-side re-score, 2026-11-03

Pre-registration: research/preregistered/2026-11-03_v3_rescore.md · program research/programs/v3_rescore.py · today ATR 307.4 (last ok day 20261015). Approximation: #1 decay, #3 R2 bound, #4 R9 family, #5 R6 NQ-only, #8 R5 latency ×1 computed; #2 holdout leak, #6 book R11, #7 one cost NOT computed (need edge_lab reruns).

**Step 0 — reproduction of v2:** 862 setups, 0 gate mismatches between this Python port and the v2 scorecard — exact. Level check: 0 level mismatches.

## Counts per level

| level | v2 | v3 (approx) |
|---|---|---|
| NOT READY | 713 | 716 |
| RESEARCH-READY | 149 | 146 |
| BUILD-READY | 0 | 0 |
| LIVE-READY | 0 | 0 |

## Gate flips (whether or not the level moves)

| gate | change | v2 PASS→v3 FAIL | v2 FAIL→v3 PASS | other flips |
|---|---|---|---|---|
| R2 | #3 lower bound | 1 | 21 | — |
| R5 | #8 latency ×1 | 0 | 11 | — |
| R8 | #1 decay | 3 | 0 | WARN→FAIL 11 |
| R9 | #4 family bar | 0 | 0 | PASS→WARN 33, WARN→PASS 13 |
| R6 | #5 NQ-only | 0 | 0 | — |

#5: spec texts declaring an NQ-only flow: none → R6 unchanged everywhere.
#8: setups with any 10:00-minute entries in the walk-forward: 498.

## Every setup whose level changes (7)

| setup | family (N, bar) | v2 → v3 | gates that moved | wf R (80 % LB) | t | holdout n, R (± SE) | stress PF v2 → v3 |
|---|---|---|---|---|---|---|---|
| cascade_gap_agree | cascade (70, 3.38) | RESEARCH-READY → NOT READY | R8 WARN→FAIL | +0.286 (+0.242) | 5.17 | 84, -0.025 (±0.144) | 1.45 → 1.45 |
| cascade_gap_agree_g05 | cascade (70, 3.38) | RESEARCH-READY → NOT READY | R8 WARN→FAIL | +0.266 (+0.225) | 5.26 | 89, -0.010 (±0.133) | 1.44 → 1.44 |
| cascade_gap_agree_pr | cascade (70, 3.38) | RESEARCH-READY → NOT READY | R8 WARN→FAIL | +0.288 (+0.244) | 5.25 | 81, -0.015 (±0.144) | 1.47 → 1.47 |
| rg_flag5_trend_narrow_not | flag (32, 3.16) | RESEARCH-READY → NOT READY | R8 WARN→FAIL | +0.288 (+0.235) | 4.60 | 28, -0.152 (±0.196) | 1.64 → 1.64 |
| rg_flag5_trend_up5_not | flag (32, 3.16) | RESEARCH-READY → NOT READY | R8 WARN→FAIL | +0.265 (+0.211) | 3.88 | 40, -0.060 (±0.159) | 1.52 → 1.52 |
| gor_gap_hw | gap_retest (84, 3.43) | NOT READY → RESEARCH-READY | R2 FAIL→PASS | +0.065 (+0.043) | 2.56 | 137, +0.021 (±0.079) | 1.11 → 1.12 |
| hw_gap_or_retest_rr075_s1 | gap_retest (84, 3.43) | NOT READY → RESEARCH-READY | R2 FAIL→PASS | +0.080 (+0.057) | 2.85 | 132, +0.038 (±0.071) | 1.15 → 1.16 |

## R9 label changes without a level change (PASS↔WARN; WARN means R12 needs 80 forward trades)

- cascade_noearn (cascade, N 70, bar 3.38, t 3.33): R9 PASS → WARN
- cascade_on_break (cascade, N 70, bar 3.38, t 3.21): R9 PASS → WARN
- cascade_rates_move_compl (cascade, N 70, bar 3.38, t 3.32): R9 PASS → WARN
- cascade_t0945 (cascade, N 70, bar 3.38, t 3.17): R9 PASS → WARN
- cascade_vvix_high (cascade, N 70, bar 3.38, t 3.38): R9 PASS → WARN
- cond_trend_vixlow (cond, N 28, bar 3.12, t 3.12): R9 PASS → WARN
- grid_cascade (cascade, N 70, bar 3.38, t 3.20): R9 PASS → WARN
- ib_break (ib, N 3, bar 2.50, t 2.73): R9 WARN → PASS
- if_mom_vband_05r (if, N 6, bar 2.64, t 2.87): R9 WARN → PASS
- if_mom_vband_confirm_hw (if, N 6, bar 2.64, t 2.69): R9 WARN → PASS
- m1_10am_all (ten_am, N 13, bar 2.89, t 3.00): R9 WARN → PASS
- m1_10am_all_hw (ten_am, N 13, bar 2.89, t 2.91): R9 WARN → PASS
- orbx5_all (orbx, N 91, bar 3.46, t 3.01): R9 PASS → WARN
- pdm_gap_hw (pdm, N 52, bar 3.30, t 3.03): R9 PASS → WARN
- rg_flag5_trend_vixhi_not (flag, N 32, bar 3.16, t 3.09): R9 PASS → WARN
- rg_gap_or_retest_trend (gap_retest, N 84, bar 3.43, t 3.38): R9 PASS → WARN
- rg_gap_or_retest_trend_not (gap_retest, N 84, bar 3.43, t 3.12): R9 PASS → WARN
- rg_gap_or_retest_vixhi_not (gap_retest, N 84, bar 3.43, t 3.35): R9 PASS → WARN
- rg_orbx15_gap_fri (orbx, N 91, bar 3.46, t 3.20): R9 PASS → WARN
- rg_orbx15_gap_mon_not (orbx, N 91, bar 3.46, t 3.35): R9 PASS → WARN
- rg_orbx15_gap_narrow_not (orbx, N 91, bar 3.46, t 3.15): R9 PASS → WARN
- rg_orbx15_gap_wide_not (orbx, N 91, bar 3.46, t 3.35): R9 PASS → WARN
- strong_open (strong_open, N 5, bar 2.58, t 2.71): R9 WARN → PASS
- vwd_orbx15_gap (orbx, N 91, bar 3.46, t 3.19): R9 PASS → WARN
- vx_gap_or_retest_skewhi_not (gap_retest, N 84, bar 3.43, t 3.28): R9 PASS → WARN
- vx_gap_or_retest_usdrise_not (gap_retest, N 84, bar 3.43, t 3.41): R9 PASS → WARN
- vx_gap_or_retest_vixpcthi (gap_retest, N 84, bar 3.43, t 3.40): R9 PASS → WARN
- vx_orbx15_gap_bigprev_not (orbx, N 91, bar 3.46, t 3.11): R9 PASS → WARN
- vx_orbx15_gap_onwide (orbx, N 91, bar 3.46, t 3.19): R9 PASS → WARN
- vx_orbx15_gap_usdfall_not (orbx, N 91, bar 3.46, t 3.32): R9 PASS → WARN
- vx_orbx15_gap_vixpctlo_not (orbx, N 91, bar 3.46, t 3.40): R9 PASS → WARN
- vx_orbx15_gap_y10rise_not (orbx, N 91, bar 3.46, t 3.44): R9 PASS → WARN
- x23_cascade_roll_all (cascade, N 70, bar 3.38, t 3.10): R9 PASS → WARN
- x23_cascade_roll_no (cascade, N 70, bar 3.38, t 3.27): R9 PASS → WARN

## Families (N setups → Bonferroni bar)

orbx 91 (3.46), gap_retest 84 (3.43), cascade 70 (3.38), pdm 52 (3.30), box 48 (3.28), calendar 33 (3.17), flag 32 (3.16), fc 30 (3.14), rgm 30 (3.14), cond 28 (3.12), orb 26 (3.10), fade 19 (3.01), pat 19 (3.01), nf 18 (2.99), event 16 (2.96), weak_day 15 (2.94), fr 14 (2.91), gap 14 (2.91), ten_am 13 (2.89), dir 11 (2.84), ema 11 (2.84), rdir 8 (2.73), bb 7 (2.69), etf 7 (2.69), pd 7 (2.69), wk 7 (2.69), bdh 6 (2.64), bos 6 (2.64), if 6 (2.64), mom 6 (2.64), smc 6 (2.64), vwap 6 (2.64), strong_open 5 (2.58), ce 4 (2.50), quiet 4 (2.50), rv 4 (2.50), x23 4 (2.50), zfl 4 (2.50), all 3 (2.50), dpa 3 (2.50), dp 3 (2.50), dpf10 3 (2.50), eu 3 (2.50), gx 3 (2.50), ib 3 (2.50), nd 3 (2.50), overnight 3 (2.50), range 3 (2.50), rd 3 (2.50), union 3 (2.50), wy 3 (2.50), biggap 2 (2.50), cta 2 (2.50), ema9 2 (2.50), exhaustion 2 (2.50), iw 2 (2.50), last 2 (2.50), london 2 (2.50), lunch 2 (2.50), nq 2 (2.50), ny5 2 (2.50), onvwap 2 (2.50), p2 2 (2.50), pdx 2 (2.50), shock 2 (2.50), td 2 (2.50), trend 2 (2.50), va 2 (2.50), asia 1 (2.50), compression 1 (2.50), data 1 (2.50), half 1 (2.50), highvix 1 (2.50), late 1 (2.50), ldn 1 (2.50), ldr 1 (2.50), m3 1 (2.50), midday 1 (2.50), on 1 (2.50), pm 1 (2.50), postclose 1 (2.50), s4 1 (2.50), sc 1 (2.50), sess 1 (2.50), ts 1 (2.50), vol 1 (2.50)

## Named cases

- **gap_or_retest**: v2 RESEARCH-READY → v3 RESEARCH-READY; wf +0.147 R (LB80 +0.117), t 4.41 (family bar 3.43), holdout n 132 +0.023 R ± 0.104 → decay no, stress PF 1.27 → 1.28; v3 gates R1:P R2:P R3:P R4:P R5:P R6:P R7:P R8:P R9:P
- **weak_day_long**: v2 NOT READY → v3 NOT READY; wf +0.099 R (LB80 +0.053), t 1.83 (family bar 2.94), holdout n 63 +0.398 R ± 0.209 → decay no, stress PF 1.16 → 1.16; v3 gates R1:P R2:P R3:P R4:P R5:P R6:P R7:P R8:P R9:F
- **monday_long**: v2 NOT READY → v3 NOT READY; wf +0.101 R (LB80 +0.047), t 1.58 (family bar 3.17), holdout n 48 +0.440 R ± 0.179 → decay no, stress PF 1.20 → 1.20; v3 gates R1:P R2:P R3:P R4:F R5:P R6:P R7:P R8:P R9:F
- **m3_volctl_close**: v2 NOT READY → v3 NOT READY; wf +0.081 R (LB80 +0.038), t 1.59 (family bar 2.50), holdout n 32 +0.154 R ± 0.162 → decay no, stress PF 1.18 → 1.18; v3 gates R1:P R2:P R3:P R4:P R5:P R6:P R7:P R8:P R9:F
- **scalp_m1_1000**: v2 NOT READY → v3 NOT READY; wf +0.057 R (LB80 +0.026), t 1.50 (family bar 2.89), holdout n 50 +0.065 R ± 0.105 → decay no, stress PF 0.82 → 1.08; v3 gates R1:P R2:P R3:P R4:F R5:P R6:P R7:P R8:P R9:F
- **cascade_gap_agree**: v2 RESEARCH-READY → v3 NOT READY; wf +0.286 R (LB80 +0.242), t 5.17 (family bar 3.38), holdout n 84 -0.025 R ± 0.144 → decay YES, stress PF 1.45 → 1.45; v3 gates R1:P R2:P R3:W R4:P R5:P R6:P R7:P R8:F R9:P
- **m1_10am_wide**: v2 RESEARCH-READY → v3 RESEARCH-READY; wf +0.119 R (LB80 +0.094), t 4.02 (family bar 2.89), holdout n 50 +0.220 R ± 0.076 → decay no, stress PF 1.43 → 1.54; v3 gates R1:P R2:P R3:P R4:P R5:P R6:P R7:P R8:P R9:P
