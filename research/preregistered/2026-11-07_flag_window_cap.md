# 2026-11-07 — Flags 09:45-11:30 with a hard cap of 2-3 trades a day (written before the run)

Founder: "so what if we trade only 9:45 to 11:30 with trail max 2-3 trades". ("trail" read as the existing measured-move exits
plus the forward-tested exit variants — the trail itself already failed in flag_r_levers; the new content here is the WINDOW
09:45-11:30 and the hard DAILY cap of 2 or 3.) Today: entries 09:45-11:00 (wf_from 15, wf_to 90), ≤ 5 trades a day
(max_daily_trades), stop once green. Known support: 2026-11-05_gap_flags_battery #2 found 11:00-13:00 gap-side flags positive
(+0.197 / +0.366 R per era, borderline) — so the extra half hour is plausible; a tighter cap cuts the left tail.

## Cells (fixed now; replay wick_flag_replay.cpp, arm-D config, NQ 2010-07 → today, cache data/edge_lab/cache)
W1 window only:   wf_to 120 (09:45-11:30), cap 5
W2 cap 2 only:    wf_to 90, max_daily_trades 2
W3 cap 3 only:    wf_to 90, max_daily_trades 3
W4 window + cap 2, W5 window + cap 3.
## Judging (fixed now)
Per cell vs base: net R per SESSION at today's cost (flag_pbo formula), eras 2010-18 (reference) / 2019-22 / 2023-26.
PASS = higher in BOTH 2019-22 AND 2023-26 AND paired-session bootstrap (5000 draws, seed 20261107) with BH-FDR q 0.05 across
the 5 cells AND ES not worse than its base in 2019-26 AND the kept 2019-26 trade count ≥ 60 % of base (a cap that just trades
less is only acceptable if per-session R actually rises, which the count guard + both-eras rule force). A PASS becomes a
forward paper variant (like wf_gap_1300), not a change to arm D, without the founder's word.

## Results
(appended after the run)
Run 2026-11-07 (programs/flag_window_cap.py → out/flag_window_cap.txt; same replay + judging as the shape grid).
**0 of 5 pass.** W1 window to 11:30: −0.005 (2019-22) / +0.020 (2023-26) — the extra half hour helps only the recent era, and
barely adds trades (the green-stop + one-position rules already ration late entries). W2 cap 2: +0.002 / −0.017. W3 cap 3:
+0.0000 / +0.0000 — identical trade counts: days with more than 3 fills essentially do not occur, so the cap is dead code.
W4 / W5: between their parents. The 2026-11-05 battery's 11:00-13:00 borderline PASS does not survive when restricted to
11:00-11:30 and stacked on arm D's rules. Arm D keeps 09:45-11:00, cap 5.

## Amendment (2026-11-07, before the run): the same 5 cells with the TRAIL exit
Founder: "test these with trail again". Identical cells and judging, but the exit is the research trail (wick_flag_replay
`trail`: no target; once a 1-minute close is ≥ +1 R the stop trails 1 tick past the previous completed chart bar; 15:55 flat)
and the reference is arm D WITH the trail (trail base), not the measured move. Known: the trail alone already loses to the
measured move (2026-11-05_flag_r_levers) — this tests only whether the window / cap cells change that ordering.

## Results — trail amendment
(appended after the run)
Run 2026-11-07 (programs/flag_window_cap_trail.py → out/flag_window_cap_trail.txt). TRAIL base: −0.006 / −0.010 / +0.056 R
per session (2010-18 / 2019-22 / 2023-26) vs the measured move at +0.098 / +0.169 / +0.137 — the trail loses in every era
before any window / cap is applied. Cells vs the trail base: **0 of 5 pass** (W1 −0.004/+0.005, W2 +0.010/−0.017,
W3 −0.003/+0.001, W4 +0.009/−0.019, W5 −0.006/+0.008). The window / cap does not rescue the trail, and the trail base is
worse than the measured move, so the whole family is rejected.
