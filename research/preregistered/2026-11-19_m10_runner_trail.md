# A trailing stop on the 10:00 trade (pre-registered 2026-11-19, before the run)
Founder: "add trail on this Flags + 10:00 trade". Program research/programs/m10_runner_trail.py → out/m10_runner_trail.txt.

FLAGS — NOT re-run: a trail on the flag rule is closed in the ledger four times. Arm F with R-distance trails 0.5 / 1 / 1.5 / 2 R, from the
entry or from +1 R, with or without the target (2026-11-09, 16 cells): best −0.02 / +0.07 R against +0.37 / +0.43 R for the wick stop +
2 × pole target; previous-bar trails (2026-11-08) and wider trails (flag_trail_wide) the same; all flags with a trail (2026-11-10, 360 cells)
0 pass. Every trail lifts the win rate to 30-56 % and removes the large winners that carry the edge.

10:00 TRADE — new. Base = the day-scaled scale-out now on the pad (stop 0.15 ATR, half at +1 R, the rest stop at the entry, 15:54).
Variants (the stop for a minute uses the best price up to the PREVIOUS minute; stop first in a shared minute; $5):
- A k: half at +1 R, the runner's stop = the better of the entry and (best price − k R), k ∈ {0.5, 1, 1.5, 2}
- B k: no scale-out, the whole position trails k R behind the best price from the entry on, no target, k ∈ {1, 1.5, 2}
- C: half at +1 R, the runner's stop one tick beyond the low (high) of the previous completed 5-minute bar, never worse than the entry
8 looks. PASS = net R per signal day above the base in 2010-19, 2020-24 AND 2025-26, paired t ≥ 2 over 2010-26.
Also printed (the founder asked about win streaks): share of green days, longest green and red runs, average green and red day in R.
