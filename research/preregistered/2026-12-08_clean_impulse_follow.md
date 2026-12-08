# Follow price only inside a "perfect" impulse — pre-registered 2026-12-08 13:50 ET, before any run

Founder 2026-12-08, with a chart picture: "lets test this idea. follow price only under these perfect conditions of the move".
The picture (1-minute NQ, EMA 9 / EMA 20, VWAP): price leaves a flat base where the two averages lie together, then steps up
candle after candle — the fast average above the slow one, both rising and fanning apart, no close back under the fast average.
Related and already closed (not re-run): flags filtered by calm / EMA hugging (FAIL; a straight 30-minute path was a lead),
EMA-pullback entries (fail controls), the momentum scan with a VWAP pullback (thin pass). New here: entering INSIDE the clean leg
itself, defined from the picture, with an average as the trailing exit.

Data: NQ 1-minute cache 2010-07 → 2026-12 (ET), regular session 09:30-16:00. Averages run on the continuous series. ATR = mean
range of the prior 14 regular sessions.

## The "perfect move" (long; short is the mirror), checked at each bar close, N = 8 bars
1. EMA 9 above EMA 20, and both above their value 5 bars earlier.
2. Each of the last 8 closes is above EMA 9.
3. At least 6 of the last 8 bars closed up, and efficiency |close − close 8 bars ago| ÷ Σ|bar-to-bar change| ≥ 0.6.
4. The 8-bar move is at least 0.10 ATR.
5. It left a base: 8 bars ago the two averages were within 0.02 ATR of each other.
6. First bar on which 1-5 all hold (none of the previous 8 bars qualified).
Entry at the next bar's open, 09:38-15:00 (5-minute chart: 10:10-15:00), one position at a time, at most 3 a day.

## Exits (2) × chart (1-minute, 5-minute) = 4 reads
- E9: the first close back under EMA 9 → out at the next open.   - E20: the same with EMA 20.
Both: hard stop at the EMA 20 value of the entry bar (R = entry − that level; trades with R under 2 points skipped), flat 15:55.
Cost 0.25 pt + 1 tick slippage on the entry and on the exit; also printed at 4 ticks a side (what the live bot paid).

## A read PASSES only if ALL hold (1-tick cost)
- at least 200 trades in each of 2010-19 and 2020-26, mean net points > 0 in both;
- pooled t ≥ 2.5, one-sided p ≤ 0.05 / 4;
- better than its twin, one-sided Welch p < 0.05. Twin = the same clock time, side, stop distance and exit rule on the PREVIOUS
  session (keeps the time of day and the trade's shape, removes the "perfect move").
Printed, not judged: win rate, mean R, trades a year, long / short split, the 4-tick result, how the move continued (mean points
over the next 5 / 15 / 30 bars from the signal).

VERDICT: PASS n of 4 / FAIL. Program research/programs/clean_impulse_follow.py → out/clean_impulse_follow.txt.
