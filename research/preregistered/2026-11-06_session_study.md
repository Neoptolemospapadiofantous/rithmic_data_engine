# 2026-11-06 — Per-session study: how each NQ session behaves, and whether our strategies depend on the session before them
(written before the run)

Founder (2026-11-05): "lets do some tests on per session. see sessions behaviours and try to adjust strategy if needed" → "I want 7".
Read-only; research/programs/session_study.py. Bars: data/edge_lab/cache/NQ.csv (1-minute, ET wall clock, 2010-07 → 2026-10-16).
Not repeated (closed, docs/intraday_search_2026-10-11.md): crypto sessions, order-flow ML, day-type prediction, the fleet matrix.

## Sessions (ET; the trading day starts 18:00 the evening before)
ASIA 18:00-01:59 · LONDON 02:00-09:29 · NY OPEN 09:30-10:59 · MIDDAY 11:00-13:59 · CLOSE 14:00-15:59.

## Part A — the session atlas (descriptive only; no decision, no search cost)
Per session, per era (2010-18 / 2019-22 / 2023-26): range ÷ the day's ATR14, path efficiency (|close − open| ÷ range), share of
trending sessions (efficiency ≥ 0.55), share of the day's volume, P(the session's direction = the direction of its first 30 min),
lag-1 correlation of 15-minute returns inside the session (> 0 momentum, < 0 reversion), and the hand-over: P(the next session moves
the same way as this one) for ASIA→LONDON, LONDON→NY OPEN, NY OPEN→MIDDAY, MIDDAY→CLOSE.

## Part B — one question per strategy (decisive)
Strategies (the live / dry books): PAIR (10:00 momentum + gap side, 1 R take), CASCADE (strong-open continuation), WEAK (weak-day long),
GOR (gap-or-retest 0.75 R), FLAGS (gap-side wick flags, arm D). Trades from the walk-forward files the account model uses
(data/readiness/{all/,}reports/*__full.wf_trades.csv; flags out/flag_tf_series/tf_12345.csv), R = net ÷ stop per trade.
Amendment before the run: WEAK has no stop (stop_pts 0, held to the close) → its R unit = 0.2 × the day's ATR (≈ the cascade's
typical stop ÷ ATR); same threshold.
Feature, known before every one of these entries (all enter ≥ 09:30): LONDON AGREES = the London session moved in the trade's
direction AND trended (efficiency ≥ 0.55). Question: do trades with LONDON AGREES earn more per trade than the rest?
PASS for a strategy: diff ≥ +0.15 R in BOTH 2019-22 and 2023-26, and permutation p ≤ 0.01 on 2019-26 (session label shuffled within
year, 5,000; Bonferroni over 5 strategies). Also reported against the reverse (LONDON DISAGREES: trended against the trade).
A pass → a paper variant with the filter (or a size tilt) — never a change to a running book. Every other number is descriptive.

## Results
(appended after the run)
Run 2026-11-06 as written (research/programs/session_study.py → out/session_study.txt).
Part A (descriptive): NY OPEN is the biggest session (0.67 × ATR, ~30 % of volume, efficiency 0.47-0.49); MIDDAY 0.58, LONDON 0.55,
CLOSE 0.47, ASIA 0.36-0.45 × ATR. Every session trends (efficiency ≥ 0.55) 37-43 % of the time. 15-minute returns have ~0 lag-1
correlation in every session and era (no momentum, no reversion at 15 m). Hand-overs are coin flips: ASIA→LONDON, LONDON→NY OPEN,
MIDDAY→CLOSE 46-53 %; only NY OPEN→MIDDAY after a TRENDING open leans to continuation (53 / 56 / 53 %). ASIA's volume share rose from
3 % (2010-18) to 6-8 %. ("first 30 min = session direction" is partly mechanical — the first 30 min are part of the session.)
Part B: **all five FAIL.** PAIR +0.09 (p 0.18), CASCADE +0.10 (p 0.17), WEAK −0.51, GOR −0.02, FLAGS −0.03 R/trade 2019-26. The recurring
shape: CASCADE (+0.24 / +0.23) and FLAGS (+0.09 / +0.28) gained from a London trend in their direction in 2010-18 / 2019-22 and LOST
from it in 2023-26 (−0.05 / −0.35) — the same fade seen in the wide-opening test (2026-11-05_flag_day_drivers.md T3). No adjustment.
