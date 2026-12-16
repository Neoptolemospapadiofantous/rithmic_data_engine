# The 10:00 trade at other session opens: a straight first half hour, then a 10–20 point 1:1 bracket (pre-registered 2026-12-16, before any run)

Founder 2026-12-16: "170 trades in 3 years is super low" → "run the session-open test now".

## On record
NY: gap side + path ≥ 0.55 at 10:00, 10 / 10 → 64 % wins, +2.44 pts, 55 trades a year (or30_box_break_pts); path ≥ 0.25 → 63 %, 93 a year (m10_frequency_ladder).
More entries a day and a first-trigger book of the other setups: both coin flips (m10_frequency_ladder, daily_book_first).
Session flag books in Asia / London / pre-market: FAIL on honest fills (2026-11-28). NEW: the path-agree trade itself at other opens.

## Test (program session_open_path.py; NQ ticks all hours `all_ticks/`, 2023-03 → 2026-03, ET)
Windows (first half hour → entry → flat): ASIA 18:00–18:30 → 18:30 → 20:30 · TOKYO 20:00–20:30 → 20:30 → 22:30 · LONDON 03:00–03:30 → 03:30 → 05:30 ·
PRE 08:30–09:00 → 09:00 → 09:29 · PM 14:00–14:30 → 14:30 → 15:55. Reference, not judged: NY 09:30–10:00 → 10:00 → 12:00 with the gap as anchor.
path = (last print of the half hour − its first print) ÷ its high–low range. A window needs ≥ 300 prints in the half hour, ≥ 300 after it,
a first print within 120 s of its start and a range ≥ 1 point.
Side: PATH = the half hour's own direction, |path| ≥ threshold · AGREE = the same, and the direction must equal the anchor's:
anchor = window open − the 18:00 Globex open (TOKYO, LONDON, PRE) · − the 09:30 open (PM) · ASIA: last print before 18:00 − the preceding 09:30 open.
Thresholds 0.55 and 0.25. Entry: market at the first print at or after the entry time + one tick. Bracket 1:1 of 10 and of 20 points,
target one tick through, stop at its print, flat at the last print before the flat time, cost 0.25 pt.
5 windows × 2 sides × 2 thresholds × 2 brackets = 40 cells.

## Verdict
A cell PASSES when: ≥ 40 trades a year · win rate ≥ 55 % · mean points after cost > 0 in each of 2023-03→24-03, 24-04→25-03, 25-04→26-03 ·
t ≥ 3.3 (40 cells). VERDICT PASS if any cell passes. A pass is a candidate for a forward record, never a rule change.

## Printed, not judged
Per window: every window traded in the half hour's direction with no threshold (the momentum baseline) and against it; the half hour's median range.
Limits known before the run: 37 months, one market; a 10-point bracket is a larger share of an overnight half hour than of the NY one.
