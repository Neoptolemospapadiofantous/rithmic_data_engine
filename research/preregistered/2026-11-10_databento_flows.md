# New Databento data, part 1: rebalance close, bonds → NQ, GC / RTY quality (pre-registered 2026-11-10)

Founder: "use this api key from new databento account to pull exactly what we need to do all the tests we want" (docs/databento_pull_2026-11-10.md).
Program: research/programs/databento_flows.py → out/databento_flows.txt. Written BEFORE any outcome was computed (only file headers,
first rows and row counts were looked at). Never edited after; dated addenda only.

## Data
Databento GLBX.MDP3 ohlcv-1m, CSV, ts_event = UTC bar start → New York wall clock: NQ.c.1, ES.c.1 (2010-06 → 2026-11), ZN.c.0 (2010-06 →),
GC.c.0, RTY.c.0 (2017-07 →), in /media/theone/381C48C51C48803C/databento_20261110/. NQ / ES front month = data/edge_lab/cache (NY wall-clock
epochs; no bars 2026-03-20 → 2026-09-18 and no RTH on quarterly expiry Fridays). Bars exist only for minutes with trades → closes are
forward-filled inside a day. Cost $5 per contract round trip = NQ 0.25 pt, ES 0.10 pt (in bp of the entry price for pooled statistics).

## T1 — index-rebalance close (hypotheses of 2026-11-10_flows_spread.md T1, unchanged)
Days: third Friday of Mar / Jun / Sep / Dec, 2010-09 → 2026-09, priced on NQ.c.1 / ES.c.1 (the next contract, the liquid one that day).
Windows 15:00 → 15:59 and 15:30 → 15:59 (close of the 14:59 / 15:29 bar → close of the 15:59 bar). Day's move = that entry price − the 09:30 open.
(a) the window CONTINUES the day's move; (b) it REVERSES it. Comparison groups from the front-month caches: monthly-opex third Fridays
(the other 8 months) and all other Fridays.
PASS: one hypothesis, one window: net > 0 in 2010-17 AND 2018-26, t ≥ 2.5 over 2010-26, ES same sign, and its mean differs from the
monthly-opex Fridays' (day bootstrap 95 % CI of the difference excludes 0). 2 hypotheses × 2 windows = 4 cells (a and b are mirror images).

## T2 — bonds lead NQ
Grid: 1-minute closes 08:30 → 15:59 ET, NQ and ZN on the same minutes.
(a) Regression, non-overlapping samples every h minutes: NQ return over the next h ∈ {1, 5, 15, 30} min on ZN's return over the last
L ∈ {1, 5, 15} min and NQ's own return over the last L min (bp; day-clustered t). Two versions: raw ZN return, and ZN return × the sign
of the trailing 20-session correlation of NQ and ZN 5-minute RTH returns (sessions d−20 … d−1). RTH 09:30-15:59, and the 08:30-09:29 window (L = 5).
(b) Trade: RTH minute t ∈ [09:35, 15:25]; ZN 5-minute move with |move| ≥ 2 sd, sd = root-mean-square of ZN 5-minute moves in the same
30-minute clock bucket over the prior 20 sessions; enter NQ at that minute's close in the direction sign(trailing correlation) × sign(ZN move);
exit after 15 min, and separately after 30 min; one position at a time. Same on ES (its own trailing correlation).
Control: the same trades moved to a random minute of the same day in [09:35, 15:25] keeping their direction, 200 runs.
Discovery 2010-19; judge 2020-26 and 2025-26.
PASS (one hold): net bp per trade > 0 in all three periods, t ≥ 3 in 2010-19, above the control's 95th percentile in 2010-19 and above its
median in both judge periods, ES net > 0 over 2010-26.

## T3 — description only (no PASS)
GC.c.0 and RTY.c.0: coverage by year (RTH days, median bars per RTH day of 390, share of days < 300 bars), so later tests know what they have.
RTY as a third market for the 10:00 path direction (pd_gap_1000 shape: gap = 09:30 open − prior RTH close; at the 10:00 close
path eff = |close − open| / RTH range so far ≥ 0.55 and the move on the gap side → signed return 10:00 → 15:55, bp), next to NQ and ES
computed the same way, and next to "every gap day, gap side" without the path gate.

## Controls against look-ahead
Trailing correlation and sd use prior sessions only; entries at a bar close, outcomes strictly later; a result with t > 10 means a bug.
