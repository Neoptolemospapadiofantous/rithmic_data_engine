# 2026-11-06 — Gap-side wick flags: battery 2 (eight filters, two exits) (written before the run)

Founder: "find more ways" → "test more". Read-only except the replay option below. Base = arm D (gap side, measured move, $130 sizing,
stop once green), NQ 2010-07 → 2026-11-05, replayed by research/programs/wick_flag_replay.cpp (the strategy's own code). Net R per trade
at today's cost (the flag_pbo.py formula, current ATR). Not tested here: gap-size bands (done 2026-11-05 r_levers lever 4 — flipped),
second-chance re-entry and scale-in (need strategy changes).

## Filters (each keeps a subset of the base trades; all known at the entry minute)
F6 ES CONFIRMS — ES's own gap-side wick flag trade, same direction, entered within ±10 min (ES replay of the same config).
F7 NQ LEADS ES — at the entry minute, (NQ − its 09:30 open) ÷ NQ ATR − (ES − its 09:30 open) ÷ ES ATR, times the direction, > 0.
F8 TWO CHART GROUPS — the 1-2 m-only and the 3-5 m-only replays both have a trade the same way within ±15 min.
F9 POLE VOLUME — volume per minute during the pole ÷ volume per minute from 09:30 to the pole start, ≥ its 2010-18 median.
F10 NOT 09:58-10:02 — drop entries in that window (the 10:00 data releases; no release calendar is available, so it is the window).
F15 NOT EXTENDED — |entry − 09:30 open| ≤ 1 × ATR.
F17 FIRST 15 MIN AGREE — (09:44 close − 09:30 open) × direction > 0.
F18 YESTERDAY AGREES — (prior RTH close − prior RTH open) × direction > 0.
PASS (filter): kept − dropped ≥ +0.15 R per trade in BOTH 2019-22 and 2023-26 and the same sign in 2010-18; within-year label
permutation p ≤ 0.005 (Bonferroni over 10); AND kept trades' total R per session not lower than the base's in 2019-26 (a filter must not
win per trade by throwing away the winners).
## Exits (replay option SPLIT_REST with EXIT_TGT=split; same entries)
E12 SPLIT + TRAIL — half off at 1 × pole, the rest trails 1 tick past the previous completed chart bar, no second target.
E13 SPLIT + BE — half off at 1 × pole, the rest's stop to the entry, target 1.5 × pole.
PASS (exit): paired per trade vs plain split ≥ +0.03 R in BOTH 2019-22 and 2023-26, bootstrap p ≤ 0.005.
A pass → a paper variant; nothing changes in the arms.

## Results
(appended after the run)
Run 2026-11-06 (replays out/flag_battery2/; research/programs/flag_battery2.py → out/flag_battery2.txt; base 1,452 trades,
+0.26 / +0.44 / +0.34 R). Replay option SPLIT_REST added (default output unchanged, verified byte for byte). **All ten FAIL.**
Filters, kept − dropped per trade 2019-26 (p): F6 ES confirms +0.01 (0.48); F7 NQ leads ES +0.18 (0.33; 2010-18 −0.40); F8 two chart
groups −0.18 (0.79); F9 pole volume +0.38 (0.06 — +0.83 in 2023-26, −0.03 in 2019-22, −0.03 in 2010-18); F10 not 09:58-10:02 −0.39
(the 10:00 window is GOOD for flags); F15 not extended −1.76 (the few far-extended flags are big winners); F17 first 15 min agree +0.32
(0.17; +0.61 in 2019-22, −0.03 in 2023-26); F18 yesterday agrees +0.04 (0.44). Every filter's DROPPED trades sum to a positive R.
Exits vs plain split (same entries): E12 trail the second half −0.13 / −0.09 R (2019-22 / 2023-26) — worse; E13 break-even on the
second half −0.02 / −0.00 — no gain. Reference: plain split beats the measured move by +0.12 / +0.10 R in 2019-22 / 2023-26 (the PBO
finding holds on the extended data). The rule, the split exit and arm E stay as they are.
