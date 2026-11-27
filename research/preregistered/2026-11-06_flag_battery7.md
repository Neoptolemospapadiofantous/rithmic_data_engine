# 2026-11-06 — Gap-side wick flags: battery 7 (written before the run)

Founder: "more research on the flags" → "keep trying to find ideas". Base = arm D, NQ 2010-07 → 2026-11-05, wick_flag_replay.cpp, net R
at today's cost; six tests → Bonferroni p ≤ 0.0083.
V1 LONG vs SHORT — a side is dropped only if its R per trade is ≤ 0 in all three eras and worse than the other (within-year permutation).
V2 EACH CHART (1-5 m) — a chart is dropped only if ≤ 0 in all three eras and worse than the rest (same).
V3 MINIMUM STOP — keep flags whose stop (scaled to today's ATR) is ≥ the 2010-18 lower tercile cut (cost is a bigger share of small
   stops); the battery-2 filter rule (≥ +0.15 R kept − dropped in BOTH 2019-22 and 2023-26, same sign 2010-18, p ≤ 0.0083, dropped
   trades' total ≤ 0).
V4 TRIGGER 3 TICKS PAST THE WICK (new knob wf_trig_ticks = 3; default 1) — per session vs base > 0 in BOTH 2019-22 and 2023-26, paired
   bootstrap p ≤ 0.0083.
V5 CLOSE CONFIRMATION (new knob wf_confirm): after the trigger trades, enter at the close of that 1-minute bar only if it closes beyond
   the trigger (else the flag is dropped); stop and target unchanged — per session vs base, same rule.
V6 HARD EXIT 12:00 (replay option EXIT_AT=1200) — per session vs base, same rule.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_battery7.py → out/flag_battery7.txt; replays out/flag_battery7/{trig3,confirm,exit1200}.csv, the
base replay re-run byte-identical to out/flag_pullback/nq_break.csv; 1,452 base trades). **Nothing passes.**
- V1 both sides positive in every era (LONG +0.29 / +0.52 / +0.43, SHORT +0.21 / +0.30 / +0.24 R) → both kept.
- V2 no chart ≤ 0 in all eras (1m +0.11 / +0.56 / +0.39, 2m +0.42 / +0.45 / +0.41, 3m +0.71 / +0.25 / +0.03, 4m +0.22 / +0.30 / −0.32,
  5m n 33) → all kept.
- V3 cut 26.7 pts: kept − dropped +0.54 / −0.08 / −0.36 R; dropped total +129 R → FAIL (small stops are the better trades since 2019).
- V4 trigger 3 ticks: per session −0.013 / −0.007 / −0.017 R, p 0.89 → FAIL.
- V5 close confirmation: 845 trades, per session −0.026 / −0.069 / −0.073 R, p 0.99 → FAIL.
- V6 hard exit 12:00: per session −0.020 / −0.046 / −0.022 R, p 0.98 → FAIL.
