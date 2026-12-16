# One trade a day: the first trigger among the passing setups, scored with a 10–40 point bracket (pre-registered 2026-12-16, before any run)

Founder 2026-12-16: "what ideas do we have that will allow us to get multiple trades a week possibly daily" → "run the daily book test now".

## On record
Each setup passes the lab on its own exit (refreshed lists `edge_lab_live/reports/*.wf_trades.csv`, flags `flags_abkcfg_trades.csv`).
Combined 10:00 + gap retest high-win-rate book (2026-11-29): 134 days a year, ~75 % wins with an ATR target. Tiny 1:1 flag scalps failed (2026-11-11).
NEW: all five as ONE book, first trigger of the day, with the founder's 10–40 point 1:1 bracket, on ticks.

## Test (program daily_book_first.py; NQ ticks with size `all_ticks/`, 09:30:00–15:55:00 ET, 2023-03 → 2026-03)
Candidates, each setup's FIRST trade of the day, side and time from its list:
WEAK (weak_day_long, 09:30) · CASCADE (so_cascade) · RETEST (gap_or_retest) — market at the first print at or after the list's entry time, one tick of slippage ·
FLAG (first flag of the day in flags_abkcfg_trades) — stop entry: the first print at or through the list's entry price within 120 s of its minute, else the first print of the next minute ·
M10 — gap side, path ≥ 0.25, market at 10:00:00 + one tick (as `m10_frequency_ladder`).
BOOK = the earliest of these that day (ties: WEAK, CASCADE, RETEST, M10, FLAG); one trade a day.
Bracket 1:1 of 10 / 20 / 30 / 40 points, target one tick through, stop at its print, flat at the last print before 15:55, cost 0.25 pt.
Profile filter: none, or POC = take the day's trade only when the entry print is on its side of the session POC (prints from 09:30 to the entry,
1-point bins; an entry with under 500 prints before it is taken). 4 × 2 = 8 BOOK cells. Each setup alone is printed as a reference.

## Verdict
A BOOK cell PASSES when: ≥ 150 trade days a year · win rate ≥ 55 % · mean points after cost > 0 in each of 2023-03→24-03, 24-04→25-03,
25-04→26-03 · t ≥ 3.0. VERDICT PASS if any cell passes. A pass is a candidate for a forward record, never a rule change.

## Printed, not judged
Which setup supplied the book's trade; each list on its OWN exit (gross − 0.25) in the tick period and over its full history; the first-trigger book of the four lists on their own exits.
Limits known before the run: 37 months; flags' fill moment is approximated from a minute stamp; the lists' own exits were tuned on these years.
