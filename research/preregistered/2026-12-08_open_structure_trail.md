# Structure change on a seconds chart in the first 30 minutes, with a short trail — pre-registered 2026-12-08 10:20 ET, before any run

Founder 2026-12-08: "what about trading first minutes market structure change with trail" → "add it as a fifth test tonight. the
trail on the seconds break structure has to be short with perfect execution".
Already closed (not re-run): break-of-structure entries 09:35–11:30 on 1–15 minute bars (all fail or ≈ the flag edge); trails on the
1-minute flags (raise the win rate, not the net; a 0.5 R trail = no edge at honest fills). New here: the SECONDS chart, the first
30 minutes only, and the question of how much of the result is execution.

Data: the collector's own NQ trade ticks in Postgres, 09:30:00–10:15:00 ET, every weekday session from 2026-09-21 to the last
completed one (about 55 sessions; the only tick-by-tick record that covers today's contract and volatility). Read-only.
This is a SMALL sample: a PASS is a lead to repeat on the 3 years of order-by-order data (2023-03 → 2026-03), never a rule to trade.

## Rule (fixed)
- Bars: 5-second bars from 09:30:00. Swing high = a bar whose high is above the highs of the 2 bars before and the 2 bars after
  (known 10 seconds later); swing low the mirror.
- Bullish structure change: the last two confirmed swing highs are falling (lower high), and a trade prints one tick above the latest
  swing high. Bearish: the mirror (rising lows, a print one tick below the latest swing low). Each swing level triggers once.
- Entry on that print, both sides, entries 09:30–10:00, one position at a time, at most 6 trades a session.
  Stop = one tick beyond the latest confirmed opposite swing; trade skipped when that risk R0 is under 2 or over 15 points.
- Exit, two versions (2 reads):
  - STRUCT: the stop moves to one tick beyond each new confirmed swing in the trade's favour (a higher low for a long).
  - HALF-R: the stop follows the best price at a distance of 0.5 × R0.
  Flat at 10:15:00 if still open.
- Fills, both printed: PERFECT = entry at the trigger level, exit at the stop price. HONEST = the first trade at least 250 ms after
  the triggering print, for the entry and for the stop. Commission 0.25 points a round trip in both.
  JUDGED ON HONEST. PERFECT − HONEST per trade is printed as the cost of execution.

## A read PASSES only if ALL hold (honest fills)
- at least 150 trades;
- mean net points a trade > 0 in the first half and in the second half of the sessions;
- t ≥ 2.5 (one-sided), Bonferroni over the 2 reads;
- better than its twin by one-sided Welch p < 0.05. Twin = the same clock time, side, R0 and exit version replayed on the PREVIOUS
  session (keeps time of day and the trade's shape, removes today's structure).
Printed, not judged: win rate, average win and loss in R0, trades a session, share exiting at the 10:15 flat, the gap-side split.

VERDICT: PASS n of 2 / FAIL. Program research/programs/open_structure_trail.py → out/open_structure_trail.txt.
