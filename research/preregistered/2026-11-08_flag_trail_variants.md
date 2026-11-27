# 2026-11-08 — Trail the previous candle: three untested versions (written before the run)

Founder: "lets check trail of previous candle on the flags". Tested before (2026-11-05_flag_r_levers.md; battery 2 E12): once a 1-minute
close is ≥ +1 R, trail 1 tick past the previous completed CHART bar, no target — worse than the measured move. Untested here:
T1 TRAIL FROM THE ENTRY — the same trail, armed at the fill (no +1 R wait) (`trail`, TRAIL_FROM=entry).
T2 TRAIL THE PREVIOUS 1-MINUTE CANDLE — armed at +1 R, the previous 1-minute bar instead of the chart bar (`trail`, TRAIL_BAR=1m).
T3 MEASURED MOVE, THEN TRAIL — nothing taken at the target; from there the stop trails the previous completed chart bar (TGT_TRAIL=1).
T0 = the old trail, re-run as reference (not a test). Base = arm D (measured move), NQ 2010-07 → 2026-11-05, net R at today's cost;
wick_flag_replay.cpp (default and old `trail` outputs verified byte-identical). Read-only; research/programs/flag_trail_variants.py.
PASS (each; 3 tests → p ≤ 0.0167): R per session vs base > 0 in BOTH 2019-22 and 2023-26, paired session bootstrap p ≤ 0.0167.
Reported: target / trail exit shares, R per trade, and the same vs the split (½ at 1 ×, ½ at 1.5 ×). A pass → the nightly 1 NQ comparison
and a paper variant; nothing live changes.

## Results
(appended after the run)
Run 2026-11-08 (research/programs/flag_trail_variants.py → out/flag_trail_variants.txt; trail exits charged the 0.5-pt stop slippage).
**All three FAIL.** R per trade 2010-18 / 2019-22 / 2023-26: base measured move +0.26 / +0.44 / +0.34; T0 old trail −0.02 / −0.04 / +0.13;
T1 trail from the entry −0.07 / −0.05 / +0.10 (every trade ends on the trail); T2 previous 1-minute bar −0.04 / −0.03 / +0.09; T3 measured
move then trail +0.23 / +0.43 / +0.37. Per session vs base: T1 −0.13 / −0.19 / −0.09, T2 −0.11 / −0.18 / −0.10 (p 1.00), T3 −0.014 /
−0.004 / +0.010 (p 0.37). The split still beats T3 (−0.011 / −0.050 / −0.029 per session for T3 vs the split).
Why: the flags' winners are impulse legs; a stop one candle behind price is hit inside the leg by an ordinary pullback, long before the
measured move. Even after the target, trailing the next candles gives back about what the runners add — the split's fixed second target
keeps more.
