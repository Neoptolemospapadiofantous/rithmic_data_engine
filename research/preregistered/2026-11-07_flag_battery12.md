# 2026-11-07 — Gap-side wick flags: battery 12, the details (written before the run)

Founder: "find more ideas to test. the win is in the details". Untested details only (checked against every flag prereg: the −2 R day
stop is 2026-11-05_flag_step_ideas.md D1, not repeated). Base = arm D (out/flag_pullback/nq_break.csv), NQ 2010-07 → 2026-11-05, net R at
today's cost; replays by wick_flag_replay.cpp (new options STOP_BUF / ADD_TIGHT / TGT_THRU; default and ADD outputs byte-identical).
Read-only; research/programs/flag_battery12.py. 5 tests → p ≤ 0.01.
D1a STOP BUFFER 2 TICKS — the stop 2 ticks further past the wick candle (STOP_BUF=2); D1b 4 ticks (STOP_BUF=4).
D2 BREAK SPEED — keep only flags whose break trades within the FIRST chart bar after the wick candle (the order lives 2 chart bars);
   filter rule of battery 2 (kept − dropped ≥ +0.15 R per trade in BOTH 2019-22 and 2023-26, same sign 2010-18, within-year permutation
   p ≤ 0.01, dropped trades' total R on 2019-26 ≤ 0).
D3 PYRAMID AT CONSTANT RISK — at +0.5 R add a second unit and raise both stops to entry − 0.25 R (total risk stays 1 R) (ADD=strength
   ADD_AT=0.5 ADD_TIGHT=1).
D4 A 10-MINUTE CHART — wf_tfs 1,2,3,4,5,10 in the same instance.
D1a, D1b, D3, D4: R per session vs base > 0 in BOTH 2019-22 and 2023-26, paired session bootstrap p ≤ 0.01.
Descriptive (not a test): TGT_THRU=1 — the measured-move target fills only once a print is 1 tick through it (fill realism).
A pass → a paper variant, forward; nothing live changes.

## Results
(appended after the run)
Run 2026-11-07 (research/programs/flag_battery12.py → out/flag_battery12.txt). **All FAIL.** Per session vs base, 2010-18 / 2019-22 / 2023-26:
D1a stop +2 ticks −0.011 / −0.024 / −0.011 (p 0.99); D1b +4 ticks −0.014 / −0.018 / −0.008 (p 0.90); D3 pyramid at constant risk +0.030 /
+0.159 / −0.028 (p 0.047); D4 10-minute chart +0.002 / 0 / 0 (one extra trade in 16 years). D2 nothing to filter: since 2019 only 10 breaks
came in the second chart bar (−0.24 / −0.90 R) — p 0.18. Descriptive: requiring the target to trade 1 tick through changes nothing
(target hit 15.6 vs 15.7 %, R per trade identical to 3 decimals) — the backtest does not lean on optimistic target fills.
