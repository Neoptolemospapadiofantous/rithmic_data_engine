# The break out of the flat base, and the "perfect move" by time of day — pre-registered 2026-12-08 14:25 ET

Founder 2026-12-08, after the clean-impulse test failed (entered 8 candles into the move): asked for the earlier entry "also at the
correct time range". The correct range = 09:30-11:00 ET, where the flag research found its edge (docs/research_2026-11-26.md).

## Part 1 (descriptive — the rule was already run and seen): the clean-impulse trades split by entry time
09:38-11:00 against 11:00-15:00, same trades, same exits. No verdict.

## Part 2 (registered): enter at the break of the base
NQ 1-minute, regular session; ATR = mean range of the prior 14 sessions. Long (short is the mirror):
- Base: the 15 bars before the break bar have a total range (highest high − lowest low) of at most 0.15 ATR, and at each of them
  EMA 9 and EMA 20 are within 0.02 ATR of each other.
- Break: a bar that closes above the base's high, closes up, and has a range of at least 1.5 × the base's mean bar range.
- Entry at the next bar's open; the first break of a base only (no signal in the previous 15 bars); one position at a time, ≤ 3 a day.
- Stop: the base's low (R = entry − base low; R under 2 points skipped). Exit: first close back under EMA 9 (E9) or EMA 20 (E20)
  → next open; flat 15:55.
- JUDGED window: entries 09:45-11:00. Printed: 11:00-15:00.
- Cost 0.25 pt + 1 tick slippage each side; printed at 4 ticks a side.

A read (E9, E20 — 2 reads) PASSES only if: ≥ 150 trades in each of 2010-19 and 2020-26 with mean net > 0 in both; pooled t ≥ 2.5,
p ≤ 0.05 / 2; better than its twin (same clock time, side, stop distance and exit on the PREVIOUS session), Welch p < 0.05.

VERDICT: PASS n of 2 / FAIL. Program research/programs/base_break_follow.py → out/base_break_follow.txt.
