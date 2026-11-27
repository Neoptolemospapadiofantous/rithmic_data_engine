# 2026-11-08 — The full knob grid on arm D (SL × EXIT × ENTRY × TRAIL × TIME × PAUSE), walk-forward judged (written before the run)

Founder: "we want to get 1-2 trades a day winners daily and I think we can. what about grids on SL EXIT ENTRY TRAIL TIME
PAUSE AND MORE". Prior measurement of this exact move (orb_rev_opt, 2026-11-04): hindsight grid cells +0.4-0.76 R collapsed
to +0.012 R under walk-forward — so the grid is run, but selection and payment are separated.

## Grid (fixed now; all cells replayed by wick_flag_replay.cpp on the arm-D config, NQ 2010-07 → today)
- ENTRY wf_entry: break / wickmid / flagmid                                     (3)
- SL EXIT_STOP: wick / flag / cap                                                (3)
- EXIT EXIT_TGT: 1 (measured move) / 1.25 / split / r2                           (4)
- TRAIL: EXIT_BE 0 / 1 (break-even after +1 R — the replay's trail family)       (2)
- TIME: wf_from/wf_to = 15/90 / 15/120                                           (2)
- PAUSE: SECOND 0 / 1 (one re-entry at the same trigger after a stop, 2-bar window) (2)
- EXIT_TIME: 0 / 60 (flat 60 min after entry if +1 R never came)                 (2)
= 576 cells. ("trail" proper — the bar-by-bar trail — is excluded: it lost to the measured move in every era twice
already; EXIT_BE covers the trail family here.)

## Judging (fixed now)
Net R per session at today's cost (flag_pbo formula). SELECTION on 2019-2022 only: rank cells by per-session R.
PAYMENT on 2023-26 only: the selected cell's per-session R vs (a) the base (break/wick/1/0/15-90/0/0), (b) the MEDIAN
cell (did selection add anything), (c) the 2023-26 oracle (the ceiling). PASS = the 2019-22-selected cell beats the base
on 2023-26 per-session R with paired bootstrap p ≤ 0.05 (one comparison — one selected cell). Also reported: trades/day
of the selected and the oracle cell (the 1-2 trades/day question), days-positive share, and how many of the top-20
train cells stay above the base in test (the "is there a plateau" question). 2010-18 is reference only, never selected on.

## Results
(appended after the run)
Run 2026-11-08 (programs/flag_mega_grid.py → out/flag_mega_grid/ + summary.csv; 576 cells, NQ 2010-07 → 2026-11).
Base: train +0.169 / test +0.137 R per session. The 2019-22-selected cell (wickmid entry, target 1.25 × pole, re-entry
SECOND on) scores +0.377 train → **+0.201 test** (test rank 13/576; median cell +0.070; oracle +0.224 — break entry, 1.25,
15-120 window, SECOND, 60-min time stop). Vs the base on test: +0.064 R/session, bootstrap p 0.25 → **FAIL** (the bar was
p ≤ 0.05). Plateau check: 16/20 top-train cells stay above the base in test, and the whole top-10 is one family (wickmid
entry + 1.25/split target ± re-entry) — the improvement is directionally real but not separable from luck at this sample.
Note wickmid alone already failed its own pre-reg (2026-11-06: ES worse, real-cost p 0.20), so this family is NOT promoted.
THE 1-2 TRADES/DAY QUESTION: no cell comes close — selected 0.44 trades/day, oracle 0.46, the frequency cap is structural
(gap side + morning window + stop-once-green), not a knob setting. 1-2 trades/day is only reachable by combining setups
(the combo book), never by tuning one.
