# Small boxes on 1-5 minute charts — three more tests (pre-registered 2026-11-20, before the run)

Founder: "what about the box range theory" → "small boxes" → "on 1m-5m" → "more tests".
Already closed and NOT re-run: fading the box edges (box_fade.cpp, 2026-10-20), the plain break of a 20+ minute box
(2026-11-19_live_range_state.md — no follow-through), the count of 1m boxes inside a flag pole (flag_inner.cpp), break → box → go at
opening-range / prior-day / overnight levels (2026-10-17_break_box.md). New here: the box break WITH the day's context, the FAILED
break, and STACKED boxes. Every number below is ours.

Program research/programs/small_boxes.py → out/small_boxes.txt. Read-only. NQ 1-minute hole-filled cache
(/media/…/databento_20261110/edge_lab_filled/cache/NQ.csv, ET wall-clock epochs), RTH 09:30-16:00, 2010-07 → 2026-11-05.

## Box (causal, the 2026-11-19 definition)
The longest run of 1-minute bars ending at t whose high-low span is ≤ W × ATR14 (ATR14 = mean of the prior 14 RTH ranges).
Two sizes: S = W 0.10, run ≥ 10 minutes (a 1-minute-chart box) · M = W 0.20, run ≥ 20 minutes (a 3-5-minute-chart box).
The box ENDS at the first bar the band can no longer hold; that bar is a BREAK if it closes outside the box's high / low.

## Shared trade mechanics
Entry at the next bar's open, entries 09:45-15:00, ONE position at a time per cell. 1 R = entry to stop, floored at 0.05 × ATR14.
Exit (the /flags bracket): half off at +1 R, the rest stop to entry, flat at the 15:54 bar's close. Stop first in a shared minute; a
stop hit in the entry bar is a loss. Cost 0.25 pt per contract round trip ($5). Net R per trade.
CONTEXT (read at the close of the signal bar, the Round 2 reads of 2026-11-20_deep_fair_value.md, all three): trade side = the gap's
side (09:30 open vs prior 16:00 close) · close on the trade side of the 09:30 open with |close − open| ÷ session range so far ≥ 0.30 ·
close on the trade side of the session VWAP.

## Cells (per size S and M → 8 verdict looks, ≈ 0.3 false PASS by chance)
- T1 BREAK WITH THE DAY: trade the break in its direction only when CONTEXT agrees. Stop = the box's opposite edge.
  Comparison = CONTEXT TWIN: 4 random minutes a day (seed 7), taken when CONTEXT passes at that minute, same bracket, 1 R = W × ATR14.
- T2 FAILED BREAK: after a break, the first 1-minute close back inside the box within 5 minutes → trade toward the other side.
  Stop = the excursion's extreme + 1 tick. No comparison (must pass on its own).
- T2c FAILED BREAK WITH THE DAY: T2 only when CONTEXT agrees with the trade side. Comparison = the CONTEXT TWIN.
- T3 STACKED BOXES: the box that breaks sits above the previous box of the same size (previous box ended ≤ 60 minutes before this
  one started, no overlap in time; this box's low ≥ the previous box's middle and its high > the previous high) and breaks UP → long;
  mirror for short. Stop = the box's opposite edge. Comparison = breaks that are NOT stacked in their direction.
Printed without a verdict: every break traded in its direction (the baseline), win rate, trades a year, long vs short.

## Pass
Net R per trade > 0 in 2010-19, 2020-24 AND 2025-26, t ≥ 2 on 2020-26, ≥ 20 trades a year in every period, AND above its comparison
on 2020-26 (where one is named). A PASS is a candidate for a forward record, not a rule. No other widths, lengths or reads after this run.

## Results
### Run 2026-11-20 (out/small_boxes.txt)
**0 of 8 cells pass.** Net R per trade 2010-19 / 2020-24 / 2025-26 (t on 2020-26):
T1 break with the day: S +0.007 / +0.069 / +0.063 (t +1.96, 175-200 a year) · M +0.051 / +0.105 / +0.104 (t +3.10, 141-161 a year) — positive, but the CONTEXT TWIN
(a random minute with the same three reads) makes +0.127 (S) and +0.116 (M) on 2020-26: the box break adds nothing to the context. Shorts ≈ 0 (S −0.08, M +0.01).
T2 failed break: S −0.115 / −0.000 / −0.080 · M −0.078 / −0.005 / −0.018 — loses. T2c failed break with the day: S −0.058 / +0.116 / −0.054 · M −0.049 / −0.036 / −0.353 — fails.
T3 stacked boxes: S −0.050 / +0.015 / −0.034 · M −0.025 / +0.063 / +0.007 (t +1.95) vs breaks not stacked +0.009 (S) / +0.031 (M) on 2020-26 — no stable gain.
Baseline, every break in its direction: S −0.042 / +0.019 / −0.003 · M +0.001 / +0.038 / +0.021 (t +1.72), winners 50 %.
Closed: a small box is not an entry trigger; with-the-day context is the whole result, and it is the 10:00 momentum family (Round 3 of 2026-11-20_deep_fair_value.md).
