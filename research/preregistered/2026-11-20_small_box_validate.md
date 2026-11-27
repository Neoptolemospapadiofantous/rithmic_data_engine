# Small box: validate the volume passes + how the box forms as a flag (pre-registered 2026-11-20, before the run)

Founder, on seeing 2026-11-20_small_box_volume.md: "well validate those again and add volume tests as well. how its formed with the
flag." → "and if there is a pattern there". Every number below is ours.

Program research/programs/small_box_validate.py → out/small_box_validate.txt. Read-only. NQ and ES 1-minute hole-filled caches
(ET wall-clock epochs), RTH, 2010-07 → 2026-11-05. Boxes S / M, CONTEXT, bracket, entry window, one position at a time per cell:
as 2026-11-20_small_boxes.md. Cost $5 a contract: NQ 0.25 pt, ES 0.10 pt. Population = the break taken WITH THE DAY.

## Part A — validate the three passes (M dry-up, M both, S both)
- CLOCK EXPECTATION: for every clock minute, the mean volume of that minute over the prior 20 sessions.
- V2p CLOCK PLACEBO: the dry-up ratio computed from the clock expectation alone (second half ÷ first half ≤ 0.8). If it splits the
  trades like the real read, the read is time of day.
- V2x EXCESS DRY-UP: (actual second half ÷ first half) ÷ (expected second half ÷ first half) ≤ 0.8 — drier than the clock explains.
  V3x = V2x AND break bar ≥ 1.5 × the box mean.
- TIME-MATCHED TWIN: context twin from 20 random minutes a day (seed 11); its 2020-26 mean re-weighted to the cell's own entry
  half-hours.
- Neighbours printed: dry-up ≤ 0.7 and ≤ 0.9. Positive years out of 17 printed. ES printed with the same rules.
VALIDATED (per pass) = the original read is above the TIME-MATCHED twin on NQ 2020-26 AND its excess version (V2x / V3x) passes the
pass rule below on NQ AND the original read on ES is > 0 on 2020-26 and above its ES complement. Otherwise NOT VALIDATED.

## Part B — the box as a flag (new cells, 3 × 2 sizes = 6 verdict looks, ≈ 0.2 false PASS by chance)
POLE = the move over the 15 minutes before the box started, in the break's direction, ≥ the box width limit (W × ATR14).
- F1 FLAG: the box follows a pole in the break's direction (continuation). Printed: FR = pole AGAINST the break, F0 = no pole.
- F2 FLAG, VOLUME OUT: F1 and mean volume of the pole's 15 bars ÷ mean volume of the box's bars ≥ 1.5.
- F3 FLAG, VOLUME OUT THEN IN: F2 and break bar ≥ 1.5 × the box mean (the textbook flag volume pattern).
Comparison = the cell's complement among breaks with the day, and the time-matched twin.

## Pass rule (Part B cells and the excess reads)
Net R per trade > 0 in 2010-19, 2020-24 AND 2025-26, t ≥ 2 on 2020-26, ≥ 20 trades a year in every period, above its complement AND
above the time-matched twin on NQ 2020-26. ES is printed for Part B, not part of its verdict. A PASS is a candidate for a forward
record, not a rule. No other thresholds, pole lengths or reads after this run.

## Results
### Run 2026-11-20 (out/small_box_validate.txt)
Net R per trade 2010-19 / 2020-24 / 2025-26 (t on 2020-26), break WITH THE DAY.
**Part A.** M dry-up: NOT VALIDATED — NQ holds (+0.096 / +0.178 / +0.134, t +4.06, above the time-matched twin +0.133, excess-vs-clock version +0.063 / +0.170 / +0.132 PASS) but ES +0.034 on 2020-26 is BELOW its complement +0.051.
M dry-up + loud break bar: VALIDATED — NQ +0.062 / +0.190 / +0.047 (t +3.36, 55-82 a year, twin@time +0.127), excess version +0.033 / +0.184 / +0.090 PASS, ES −0.008 / +0.100 / +0.033 (2020-26 +0.084 vs complement +0.029, t +1.71).
S dry-up + loud break bar: VALIDATED — NQ +0.022 / +0.176 / +0.073 (t +2.67, 59-86 a year, twin@time +0.107), excess version PASS, ES −0.020 / +0.132 / +0.108 (2020-26 +0.126 vs +0.057, t +2.06).
Limits of the two VALIDATED cells: the margin over a random entry on the same kind of day is +0.03 … +0.05 R; ES 2010-19 is negative; NQ 2025-26 is small (+0.047 / +0.073 on ~100 trades); shorts ≈ 0 (NQ 2020-26 long +0.21, short +0.03 … +0.05). Clock placebo on NQ M (+0.226, n 169 on 2020-26) says part of the dry-up read is time of day; the excess read still passes. Candidate for a forward record on the long side only, not a rule.
**Part B (box as a flag): 0 of 6 pass.** Pole with the break: NQ M +0.169 / +0.107 / +0.219 (21-25 a year, t +1.40, twin@time +0.131), NQ S +0.115 / +0.023 / +0.284 (t +1.41) — positive, too few and not above the twin. Volume out / out-then-in: 3-25 trades a year, no verdict possible (NQ M out-then-in +0.078 / +0.516 / −0.201 on 78 / 19 / 6 trades).
Pole AGAINST the break loses: NQ S −0.114 / −0.034 / −0.073, ES S −0.098 / −0.023 / −0.226, ES M −0.137 / −0.390 / −0.455 (few trades on M) — the one consistent formation read, a skip.
Without the day filter the flag formation is ≈ 0 on every break (NQ M 2020-26 +0.024, S +0.012).
