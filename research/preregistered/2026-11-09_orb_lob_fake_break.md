# 2026-11-09 — Is the ORB break real or fake? The MBO order book at the break (written before the run)

Founder: "lets add both [5m and 15m] but can we check on lob data if its a fake orb or not". Read-only. The book/flow features of
2026-11-06_mbo_flag_break.md (mbo_flag_break.cpp, unchanged) measured at the ORB break instead of the flag break.

## Trades
ORB 15 and ORB 5, gap side, stop 1 tick past the range midpoint, hold to 15:55, one a day, earnings mornings skipped (orb_new.py run(),
the built leg and its 5-min sibling), entries 2023-03-01 → 2026-03-19 (the MBO archive, Databento GLBX NQ.c.0). Trigger = range high +
1 tick (longs) / low − 1 tick (shorts); entry minute converted ET → UTC. BREAK = the first trade print at/through the trigger inside the
entry minute; trades with no such print are dropped and counted. Outcome: R = (pts − 0.25) / risk; FAKE = the stop was hit.

## Features (all known at or before the break) — as the flag study
SIZE_AT_TRIG, SIZE_BEST, SIZE_TRIG_30S_AGO, PULL30 (size now − 30 s ago), AGG10, AGG60, IMB5, IMB10, ICEBERG, SPEED (CANCEL_SHARE is
degenerate by construction, not tested). CONTROL moment (reported only): the first print 2 ticks inside the range from the trigger in the
5 minutes before the break.

## Test, per ORB length separately (2 × 10 features)
DISCOVERY 2023-03 → 2024-09, CONFIRMATION 2024-10 → 2026-03. Tercile cuts on discovery; top − bottom R per trade (Welch); BH-FDR q 0.05
across the 10 features of that ORB in discovery. PASS = FDR-significant in discovery AND same sign with p ≤ 0.05 in confirmation AND the
kept trades' total R (top or bottom tercile per the sign) not lower than all trades' total. Also shown: fake (stop) rate by tercile.
Expected ~150 trades per period per ORB; under 100 in a period = "too small to conclude".
A PASS is a filter candidate for paper/dry (skip the break when the book says fake), never a live change by itself.

## Results
(appended after the run)

### Run 2026-11-09 (mbo_flag_break.cpp over 37 MBO months → programs/out/orb_lob/features_{15,5}.csv; programs/orb_lob_score.py → score_{15,5}.txt)
ORB 15: 322 breaks scored (329 trades, 7 no ATR/half days), discovery 158 (+0.088 R), confirmation 164 (+0.172 R). ORB 5: 313 scored,
discovery 166 (+0.183 R), confirmation 147 (−0.051 R). Every break print fell inside the entry minute (median 14-16 s in).
**0 of 20 pass; no feature is FDR-significant in discovery for either ORB (smallest p 0.16).** The book at a break that holds and at one
that is stopped looks the same (medians real vs fake, ORB 15: size at the trigger 6 / 6 lots, aggressor share 10 s 0.66 / 0.65,
imbalance 5 ticks −0.22 / −0.22; ORB 5 alike). Same sign in both periods but far from significant (a hypothesis, nothing more): resting
SIZE_AT_TRIG higher → better (ORB 15 +0.29 / +1.14 R top − bottom, top n 50 / 19; ORB 5 +0.74 / +0.63), PULL30 (ORB 15 +0.42 / +0.49).
Answer to "fake ORB or not": the order book at the break does not tell them apart, as for the flags (2026-11-06). No filter added.
