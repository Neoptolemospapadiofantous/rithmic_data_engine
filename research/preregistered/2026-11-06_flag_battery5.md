# 2026-11-06 — Gap-side wick flags: battery 5 (written before the run)

Founder: "more tests". Base = arm D, NQ 2010-07 → 2026-11-05, wick_flag_replay.cpp, net R at today's cost; Bonferroni over 5 → p ≤ 0.01.
Y1 TARGET CAPPED BY THE DAY'S REMAINING RANGE (replay option TGT_CAP=1): target distance = min(k × pole, max(R, ATR − (session high −
   session low so far, 09:30 → entry))). PASS: per session vs base > 0 in BOTH 2019-22 and 2023-26, paired bootstrap p ≤ 0.01.
Y2 WINDOW FROM 09:35 (wf_from 5 instead of 15): per session vs base, same rule.
Y3 POLE LAUNCHED FROM VWAP — |price at the pole start − session VWAP then| ≤ 0.1 × ATR (filter).
Y4 VIX — prior CBOE close < 15 / 15-20 / ≥ 20; a band is dropped only if ≤ 0 R per trade in all three eras and worse than the others
   (p ≤ 0.01).
Y5 5-DAY TREND AGREES — (prior close − the close 5 sessions earlier) × direction > 0 (filter).
Filters (Y3, Y5): the battery-2 rule (≥ +0.15 R kept − dropped in BOTH 2019-22 and 2023-26, same sign 2010-18, p ≤ 0.01, dropped trades'
total ≤ 0 in 2019-26).

## Results
(appended after the run)
Run 2026-11-06 (replay option TGT_CAP added — default output unchanged byte for byte; out/flag_battery5/; flag_battery5.py →
out/flag_battery5.txt). **Nothing passes; nothing dropped.**
- Y1 target capped by the remaining range: per session −0.042 / −0.042 / −0.011 vs base (p 0.91) — capping cuts the big winners.
- Y2 window from 09:35: per session +0.021 / +0.006 / +0.012 (p 0.29) — slightly more R, not significant.
- Y3 pole launched from VWAP: kept − dropped +0.25 / +0.46 / −0.03 (p 0.32). Y5 5-day trend agrees: −0.41 / +0.18 / +0.58 (p 0.10).
- Y4 VIX: < 15 +0.09 / +0.77 / +0.57, 15-20 +0.44 / +0.56 / +0.36, ≥ 20 +0.38 / +0.30 / −0.05 — no band ≤ 0 in all eras.
