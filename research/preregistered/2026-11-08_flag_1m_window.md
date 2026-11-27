# 2026-11-08 — The 1m wick flag, 09:30-11:30 (written before the run)

Founder: "test the 1m flag for 9:30 - 11:30". One cell vs arm D: 1-minute chart only (wf_tfs "1" — base uses 1-5) and the
entry window 09:30-11:30 (wf_from 0, wf_to 120 — base 15/90). Everything else arm D (gap side, stop once green, ≤ 5,
measured move, NQ 2010-07 → today, wick_flag_replay).
Judging (fixed now): net R per session at today's cost vs base; PASS = higher in BOTH 2019-22 and 2023-26 AND
paired-session bootstrap p ≤ 0.05 (one comparison, seed 20261108); ES on the base windows as the control read.
Also reported: trades/day and the 2010-18 era (reference). Also decomposed: 1m-only at the base window, and base tfs at
0-120, so a pass/fail can be attributed to the chart vs the window.

## Results
(appended after the run)
Run 2026-11-08 (programs/flag_1m_window.py → out/flag_1m_window.txt). **All FAIL.**
1m-only + 09:30-11:30: −0.060 (2019-22) / +0.004 (2023-26) per session, p 0.84. Decomposed: 1m-only at the base window
−0.054 / −0.011 (the 2-5m charts carry real weight — the 1m alone loses a third of the edge); base tfs at 09:30-11:30
−0.006 / +0.024 (the early 09:30-09:45 minutes plus 11:00-11:30 help only the recent era, as in the window/cap test).
The asked-for cell inherits the worse half of each. Arm D unchanged.

## Amendment (2026-11-08, before the run): the same cell with the TRAIL exit
Founder: "1m with trail". The asked cell (wf_tfs 1, wf_from 0, wf_to 120) with the research trail (wick_flag_replay
`trail`: no target; once a 1-minute close is ≥ +1 R the stop trails 1 tick past the previous completed chart bar).
Judged per session vs (a) the same 1m cell at the measured move and (b) the trail base (all charts, base window) —
the trail alone already loses to the measured move everywhere, so the question is only whether 1m changes that.
PASS = beats the 1m measured-move cell in BOTH 2019-22 and 2023-26, bootstrap p ≤ 0.05 (seed 20261108).

## Amendment 2 (2026-11-08, before the run): the same cell with BREAK-EVEN at +1 R
Founder: "or be". The 1m 09:30-11:30 cell with EXIT_BE=1 (stop to the entry once a 1-minute close is ≥ +1 R; target stays
the measured move). Same judging vs the 1m measured-move cell. Known prior: BE at +1 R already failed on arm D
(2026-11-05_flag_r_levers: turns big winners into scratches).
