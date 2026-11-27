# "Test all we can" round (2026-11-08)

Founder: "test all we can. correctly obviously. Also what do you think about the ORB with all the new information we have".
Data: NQ 1-minute bars 2010-07 → 2026-11-06 (edge_lab cache, ET wall clock), daily 10-year yield (macro.csv), release dates
(releases.csv: cpi / ppi / nfp), FOMC dates (fomc.txt), mega-cap earnings (inputs_earnings). Cost 0.25 pts a trade (NQ $5).
Discovery 2010-07 → 2019-12, confirmation 2020-01 → 2026-11, cut points / picks frozen from discovery. 1 NQ = $20 a point.

## T1 ORB with what the flag work taught (orb_new.py)
Opening range = 09:30 + {5, 15, 30} min. Entry: stop order 1 tick beyond the range, first touch until 11:30, ONE trade a day.
Direction filter: {any break, gap side only, against the gap only} (gap = 09:30 open vs prior RTH close). Stop: {other side of the
range, range midpoint}. Target: {1× range, 2× range, hold to 15:55}. Mega-cap earnings mornings skipped. = 54 cells.
Lessons applied, fixed in advance: far targets vs near; gap side; no break-even / trailing; earnings skip.
Control: the same trades with the direction flipped at the same entry (random-direction extreme).
PASS (cell): ≥ +0.10 R a trade in BOTH periods, confirmation t ≥ 2, beats the flipped control in both, ≥ 50 trades a year.
Grid health: share of cells positive in confirmation, rank correlation discovery → confirmation. The discovery-best cell is judged.

## T2 Combined book on 1 NQ (book_combo.py)
Daily P&L of arm F (wide 1m flag, ≤ 2 a day, no green stop) + so_cascade + weak_day_long + gap_or_retest (readiness wf_trades, raw
gross points − 0.25). Reported: correlation of daily / monthly P&L between legs, losing months %, max drawdown, $/yr, alone vs combined.
No pass bar (descriptive) — the question is whether the legs pay in different months.

## T3 Prior-day 10-year yield change as a pre-open read for the arm F flags (pre-open, known)
Δ10y = yesterday's close yield − the day before. Hypothesis: NQ flags in the direction opposite to rising yields (bear flags after a
yield rise, bull flags after a fall) do better. Tercile of Δ10y × flag side, same test as flag_roc.py (Holm over 2 reads: signed, |Δ|).

## T4 Release days for the arm F flags
CPI / PPI / NFP (08:30) and FOMC days vs other days: mean R per flag, both periods. PASS (to skip or size): same sign both periods with
confirmation t ≥ 2.
