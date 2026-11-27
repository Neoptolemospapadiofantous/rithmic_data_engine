# Overnight fade grid, ES first (2026-11-08)

Founder: "Asia/London fade grid (ES is good lets try that as well)". Reason it is worth re-running: globex_mr.py (2026-11-06) charged
ES the NQ cost (1.36 pts + 0.5 on a stop = $68-93 a round trip on ES, ~4x the real ~$15-25), so its "ES negative everywhere" verdict
is not a fair test; session_mr.cpp found ES reverts MORE overnight than NQ (VR60 0.70 / 0.85 vs NQ 0.82-0.91).

Data: ES (decides) and NQ (confirms) 1-minute bars, data/edge_lab/cache, 2010-07 → 2026-11-05, ET wall clock. ATR = 14-session RTH ATR
from the same bars (prior days only). Anchor: VWAP and volume-weighted SD from 18:00 ET, values as of the PREVIOUS minute (no look-ahead).
Cost (round trip, points): ES 0.10 commission + 0.25 extra on a stop exit; NQ 0.25 + 0.25 on a stop. Limit entries and targets fill at
their price (a touch counts for the entry; the target needs a print 1 tick through). Also reported at 2x cost.

Grid (168 cells per market):
- signal (7): price reaches VWAP ± k·SD, k = 1, 1.5, 2, 2.5  |  price ≥ m·ATR from the window's first price, m = 0.15, 0.25, 0.35
- target (2): back to the mean (VWAP / the window's first price, fixed at entry)  |  halfway to it
- stop (3): 1× the target distance beyond entry  |  2× (wide, high win rate)  |  none (time exit only)
- window (4): ASIA 20:00-23:00  |  LONDON 03:00-06:00  (the founder's 3-hour windows)  |  ASIA 18:00-02:00  |  LONDON 02:00-09:30
Entries only inside the window; every trade flat 60 minutes after the window ends (09:25 at the latest); ≤ 2 trades per window, one
at a time; a bar that touches both stop and target counts as the stop.
Control: each trade's twin = market entry at the same clock minute on 5 random OTHER days of the same month, same direction, same stop /
target distances in ATR units.

Selection: per market, cells with ≥ 150 trades in DISCOVERY 2010-07 → 2019-12 ranked by mean points per trade after cost.
PASS (ES): the discovery-best cell, and the top-10 as a group, are > 0 after cost in CONFIRMATION 2020-01 → 2026-11 with t ≥ 2, beat
their twins by ≥ 0.10 R (p ≤ 0.01), stay > 0 at 2x cost, and NQ has the same sign 2020-26. Grid health reported: share of cells > 0 in
confirmation and the discovery-confirmation rank correlation. Nothing goes to paper or live from this file.
