# VWAP band + absorption, then the confirmation candle — Zak Elga's rule, on ticks (pre-registered 2026-12-15, before any run)

Founder 2026-12-15: sent instagram.com/p/Dg-mLH0suFO ("Price tags the plus two band and I still don't short it. The order flow has to
confirm the level first"), then "find his youtube video and test the exact rule".
Source: youtube.com/watch?v=1MhshigeFcA "How I Made $96,000 in 45 Days Reading Absorption on the Footprint" (Zak Elga, 2026-11-01), transcript read.

## What he says (his words, shortened)
Key level: "the minus 2 standard deviation … the minus 1.5 VWAP, or your value area highs and lows". At a low "you want to see heavy sellers
stepping in but price not rewarding"; "I want to see big ratios … a bunch more sellers than buyers at this specific low" (his examples:
149 v 104, 164 v 32, 241 v 152, 161 v 102). "You don't want to enter right there … wait for that absorption to finish and then buyers lifting
price up … that's where you want to enter" (his short example: "a nice big candle going down, which is your entry"). Mirror at highs.
NOT stated in the video: the footprint timeframe, the VWAP anchor, the stop, the target, and any number for "big ratio". Those are fixed
below by me, before the run. His wider framework (prior session market profile, discretion) is not reproduced.

## On record
Fade of ± 2 / 3 SD without order flow: 2026-12-14 FAIL 0 of 48. Order-flow triggers on VWAP-SD entries from 1-minute aggressor volume:
2026-10-28, nothing beat the baseline. Levels + absorption, first signal: 2026-11-24 FAIL. NEW: absorption measured per price at the
extreme from the tick stream, with his wait-for-the-candle entry.

## Data
Ticks `…/databento_20261110/open_ticks/*.csv.zst` (NQ.c.0 trades with aggressor side, 09:25–11:40 ET, 2023-03 → 2026-03).
Bands from `edge_lab_live/cache/NQ.csv` 1-minute bars: VWAP of typical price × volume and its volume-weighted SD, through the PREVIOUS
minute. Two anchors: RTH (09:30) and ETH (18:00 the evening before). ATR14 = mean RTH range of the prior 14 sessions.

## Rule (short side; long side mirrored at the lower band). 1-minute bars built from the ticks.
1. Touch: a bar 09:45–11:15 whose high ≥ VWAP + k SD (k = 2.0 and 1.5). The battle starts; H = the highest print since the touch.
2. Confirmation: within 5 bars after the bar that made H, with no higher print, a bar that closes below its open AND below the low of the
   bar that made H. A new high restarts the 5 bars. No confirmation → no trade.
3. Absorption: over the battle (first touch bar → confirmation bar), aggressive buy volume B and sell volume S traded at prices within
   2.00 points of H. ABSORBED when B ≥ R × S and B ≥ 100 contracts (R = 1.5 and 2.0).
4. Entry: short at the first print after the confirmation bar closes. Stop H + one tick, filled at the first print at or above it, at
   that print's price. Target 1 R or 2 R (limit, filled when a print trades one tick through). Flat at the last print before 11:39:30.
   Cost 0.25 pt. R = points after cost / (stop − entry).
5. Per side: one battle / trade at a time, at most 3 trades a day. The trade stream is every confirmed touch; ABSORBED is the subset he
   would take, NOT ABSORBED (B < S) and ALL are the references.

## Cells: 2 anchors × 2 bands × 2 ratios × 2 targets = 16 judged (long + short pooled; sides shown apart)
Periods A 2023-03 → 2024-03, B 2024-04 → 2025-03, C 2025-04 → 2026-03.
PASS: ≥ 20 trades in each period; mean R > 0 in A, B and C; pooled t ≥ 3.0; mean R above the ALL group's (same anchor, band, target) in
each period. Reported: trades, mean R, win rate, PF, and the same for ALL and NOT ABSORBED.
Program verdict: PASS when at least one cell passes. A pass is a candidate for a forward record, never a rule change.
Limits to state with the result: mornings only (tick file ends 11:40), 37 months, my numbers for what he does by eye.

Program research/programs/band_absorption.py → out/band_absorption.txt. One run.
