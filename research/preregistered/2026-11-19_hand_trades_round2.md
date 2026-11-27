# The two hand trades, round 2 — more signal days, hand delay, late signals, calendar, the two as one book (pre-registered 2026-11-19, before the run)
Founder: "more tests" (after "only 40 times it goes" and the parameter grid). Program research/programs/hand_round2.py →
out/hand_round2.txt. Bars data/edge_lab/cache/NQ.csv; flags = out/flags_abkcfg_trades.csv (3,068 arm F trades); calendar =
research/programs/inputs_20261119/calendar_events.csv (Postgres `calendar`, read-only export: fomc / nfp / cpi / ppi) and
data/edge_lab/cache/events.csv (mega-cap earnings sessions). 10:00 trade = the /flags card's rule (45-minute efficiency ratio, VWAP and
open side gates) with the passed ATR scale-out (stop 0.15 ATR, half at +1 R, rest stop to entry, 15:54); net R at $5 (0.25 pt).

Seen BEFORE writing this (part A of 2026-11-19_param_grid_faster_trigger had finished): the walk-forward picked "efficiency ratio ≥ 0.20"
in every year, and it earned the base's total R on 2.4× the trades. R1 is the direct test of that lead and is therefore NOT a blind test:
it can confirm the lead on the marginal days only; a PASS means "candidate for a forward record", not a rule.

- R1 THE MARGINAL DAYS: signal days with efficiency ratio 0.20-0.30 (the days today's 0.30 bar leaves out), traded alone, the same exit.
  PASS: net R per trade > 0 in 2010-19, 2020-24 AND 2025-26, t ≥ 2 on 2020-26. Also printed: the 0.10-0.20 band (the next step down).
- R2 HAND DELAY (description, no verdict): the same signal entered at the open of 10:00, 10:01, 10:02, 10:03, 10:05, 10:10 — net R per
  signal day by period. This is the cost of being slow.
- R3 LATE SIGNALS: on days with NO signal at 10:00, the same rule (0.30) read at 10:15, 10:30 and 11:00; the first time it passes, enter at
  the next minute's open, the same exit. PASS as R1.
- R4 CALENDAR AND CONTEXT on the 10:00 trade, each a SKIP rule: FOMC day · CPI morning · NFP morning · mega-cap earnings session ·
  signal AGAINST the morning gap (09:30 open vs the prior 16:00 close). Filter PASS (the 2026-11-10 rule): skipped net R < 0 in 2010-19 AND
  2020-26, kept > all in both, 2025-26 kept ≥ all, total R kept ≥ 90 % of all in 2020-26.
- R5 FLAGS × THE STRAIGHT MOVE: a flag whose last 45 minutes are NOT a straight move on its side (efficiency ratio < 0.30, or the move is
  the other way) → skip. Filter PASS as R4. Printed: R per flag by agree / not.
- R6 THE TWO AS ONE BOOK (information, no verdict): flags and the 10:00 trade together, 1 R of risk per trade, by period — R per year,
  trades per year, share of months negative, worst day, longest run of losing days, maximum drawdown in R, the correlation of the two on
  days both trade, and the same numbers for flags alone and the 10:00 trade alone (base 0.30, and with the 0.20 bar).
Ten verdict looks (R1, R3, 5 × R4, R5 + the two extra prints are not verdicts): about half a false PASS by chance.
