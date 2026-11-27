# More of the 2026-11-05 trade — wick-offs of the EMA / the VWAP bands AFTER 10:00 on signal days (pre-registered 2026-11-19, before the run)
Founder, after m10_wick_grade: "we want more of those I think" → "lets test". Program research/programs/m10_wick_reentry.py →
out/m10_wick_reentry.txt. NQ 1m cache, $5 (0.25 pt) a contract.

Seen before writing this (m10_wick_grade, same day): a wick off EMA 9 / 20 within 10:00-10:02 with entry at 10:03 PASSED (+0.119 / +0.605 /
+0.525 R vs the rest −0.006 / +0.172 / −0.253, t 2.46); the single-candle A+ (EMA and band together) FAILED on 29 days. So this is a
follow-up with a prior, not a blind test. Closed earlier in the ledger on ALL days: EMA 9 / VWAP pullbacks, the VWAP-level book, the
VWAP-SD wave, flags × fast EMA. New here: the wick-off taken ONLY on days with the 10:00 signal, in the signal's direction.

Day set: days with the card's 10:00 signal (direction d). From the 10:03 candle on, a WICK-OFF candle = it opens on the trade's side of
the level (level as of the previous close), its adverse extreme reaches the level, it closes back on the trade's side AND in the
trade-side half of its own range. Enter at the next candle's open. One position at a time; FIRST wick-off of the day only (verdict), up
to 3 a day printed.
Levels: E9 · E20 · VB (VWAP from 09:30 or VWAP ± 1 SD, whichever is the nearest on the adverse side) · E20+VB (the same candle wicks
off EMA 20 and a VWAP level — the founder's A+).
Stops: WICK = 1 tick beyond the wick's extreme (skipped when that is < 3 pts) · ATR = 0.15 × ATR(14). Exit: half at +1 R, rest stop at
entry, flat 15:54. Windows: to 11:30 · to 14:00. 16 cells.
Controls, per cell: (N) the same rule on days WITHOUT the signal (direction = the 45-minute move at 09:59 that failed the gates);
(O) signal days, the mirrored rule AGAINST the signal.
PASS = net R per trade > 0 in 2010-19, 2020-24 AND 2025-26 with ≥ 30 trades in 2020-26, t ≥ 2 on 2020-26, AND 2020-26 mean above both
controls. About 0.4 false PASS expected by chance over 16 correlated cells. A PASS is a candidate for the forward record (and a pad), not a rule.
