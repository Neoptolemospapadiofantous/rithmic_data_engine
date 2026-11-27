# 2026-11-09 — Arm F flags only when volume is coming in; R-distance trailing stops (written before the run)

Founder: "can we test the flags only on sessions of the day where volume comes in. and test it with 0.5R trail 1R etc".
Trades: arm F as configured (config/lucid50flex_flags_wide_config.json, 2026-11-09 fix: 1m wide rule, gap side, ≤ 2 a day, no green
stop, earnings + CPI skip, flat 15:55), wick_flag_replay over the edge_lab NQ cache 2010-07 → 2026-11-06; ES = same config on the ES
cache, R only. R = (pts − 0.25) ÷ |entry − stop|; 1.0 pt shown as a stress. Periods 2010-19 / 2020-26.

## A — volume coming in
busy15 = volume of the 15 one-minute bars before the entry minute (from 09:30 if fewer) ÷ the mean volume of the SAME clock window
over the prior 20 sessions (needs ≥ 10). Arm F trades 09:30-11:30, which is always loud in absolute terms, so "coming in" is measured
against what is normal for that minute. Rule tested: take only flags with busy15 ≥ 1.0 (louder than normal for that time).
PASS (all): (1) R of busy flags minus quiet flags ≥ +0.10 in both periods; (2) skipping the quiet flags raises total net points in both
periods; (3) that gain beats ≥ 95 % of 1,000 random skips of the same number of flags in the same period; (4) same sign of the R
difference on ES in both periods; (5) (1) and (2) hold at 1.0 pt.
Descriptive only: busy30, thresholds 0.8 / 1.25 / 1.5, terciles, "rising" (last 15 min louder than the 15 before, both clock-normalised).

## B — R-distance trailing stop
TRAIL_R = k: after each completed 1-minute bar the stop ratchets to (best high/low since entry) − k × R (never loosens; updated at the bar
close, so it acts from the next bar). TRAIL_ARM = a: the trail starts only once that best price is ≥ a × R past the entry (a = 0: from
the entry). Grid: k ∈ {0.5, 1, 1.5, 2} × a ∈ {0, 1} × target ∈ {kept (the config's measured move), none} = 16 cells, against the base
exit (wick stop + measured-move target).
PASS for a cell (all): total net points AND R/flag above the base in both periods; the per-day difference (cell − base, every trading
day) t ≥ 2.0 in 2020-26 and > 0 in 2010-19; still ahead at 1.0 pt; ES R/flag difference > 0 in both periods. 16 cells: a pass needs
t ≥ 2.0 against a background where the 2026-11-08 management grid found every trail below the base (prior: expect FAIL).

## Result (2026-11-09, programs/flag_volume_rtrail.py → out/flag_volume_rtrail.txt; replay TRAIL_R/TRAIL_ARM/TRAIL_NOTGT added to
wick_flag_replay.cpp — with the knobs off it reproduces the base trades byte for byte) — A FAIL, B FAIL (all 16 cells)
A: 55 % of arm F flags come in louder than normal for their minute. Busy flags earn more per trade in both periods (+0.45 vs +0.28 R
2010-19, +0.50 vs +0.34 R 2020-26; bar 1 PASS) but the quiet flags still make money (+610 / +3,124 pts), so skipping them LOSES money
(bar 2 FAIL); the 2020-26 skip beats only 62 % of random skips (bar 3 FAIL); ES shows nothing (+0.015 / −0.026, bar 4 FAIL). At 1.0
pt the quiet 2010-19 flags are ≈ 0 (−22 pts). Descriptive: no threshold holds in both periods — busy ≥ 1.5 is +0.88 R in 2010-19 and
+0.09 in 2020-26; the very quiet (< 0.8) are −0.04 R in 2020-26 but +0.36 in 2010-19. Same shape as the path-agree test: a ranking
signal, not a filter.
B: every R trail is far below the base exit in both periods (base +0.37 / +0.43 R, +2,376 / +8,436 pts). Best cell (2 R trail):
−0.02 / +0.07 R, +186 / +2,715 pts; 0.5 R trail: −0.02 / +0.06 R with 39-52 % winners (base 15 %); per-day difference t −3.3 to
−4.4 in every cell; ES worse in every cell. The trail turns the rare big runs into small wins — same as the 2026-11-08 candle trail.
Arm F stays as configured (wick stop + measured-move target).
