# More tests on the nine surviving edges (pre-registered 2026-11-13, before any run)

Founder 2026-11-13: "more tests" (after the timing / exits / sessions study, same file family). Same trades, eras and cost as
2026-11-13_timing_exits_sessions.md. Program research/programs/timing_more.py → research/programs/out/timing_more.txt.

E. Intraday state KNOWN AT ENTRY (can be traded), for the intraday-entry edges: path efficiency 09:30 → entry
   (|px − open| / sum of 1m |moves|), range so far / ATR, price on the trade side of the session VWAP (yes / no), move since the open
   with / against the trade. Buckets: efficiency < 0.2 / 0.2-0.4 / ≥ 0.4; range < 0.4 / 0.4-0.7 / ≥ 0.7 ATR. Skip rule as part D:
   net < 0 in all three eras, n ≥ 30 each. Keep rule (take ONLY a bucket): above the edge's all-trade net in all three eras AND
   n ≥ 30 each — reported as a candidate, not adopted.
F. Plateau around the one exit pass: targets 2 / 2.5 / 3 / 3.5 / 4 R on gap_or_retest, gap_breakout, es_gap_or_retest. A real effect
   shows neighbours (2.5, 3.5) also at or above 2R in all three eras; a lone spike at 3R = noise.
G. Cost stress: each edge at +1 and +2 pts (NQ) / +0.25 and +0.5 (ES) per trade on top of the file cost: is net still > 0 in
   2019-22 and 2023-24?
H. Randomness of the money path: 1 MNQ / 1 MES per trade, 2019-01 → last trade, monthly block bootstrap (5,000 resamples of
   calendar months) per edge and for the book of all nine summed per day: median annual $, 5th-percentile annual $, P(losing
   year), median and 95th-percentile max drawdown. Information for sizing; no pass rule.

## Result 2026-11-13 (after the run; rules unchanged) — research/programs/out/timing_more.txt
- F. Plateau: gap_or_retest has ONLY 3R at/above 2R in all three eras (2.5R: +0.39 vs +0.42 in 2010-18; 3.5 / 4R below in
  2019-22) → by the rule its 3R pass is a lone spike. But the two sibling edges show a plateau (gap_breakout 3-3.5R,
  es_gap_or_retest 2.5-3.5R). Reading: "a wider target than 2R" is a small, family-wide effect; the gap_or_retest_3r paper
  candidate stays, flagged WEAK (lone spike on its own edge, t ≈ 1 holdout).
- E. State at entry: no skip. Keep-only candidates: gap_or_retest efficiency 0.2-0.4 and range 0.4-0.7 ATR, gap_breakout efficiency
  ≥ 0.4, cascade_noon efficiency 0.2-0.4 (≈ 70 looks → about chance). Consistent shape: the least straight path since 09:30
  (efficiency < 0.2) is the weakest bucket on gor / gap_breakout / cascade_noon in every era (still positive) — the trend-day proxy
  at entry. Not adopted; would need its own spec + holdout.
- G. Cost: every edge except weak_day_long survives +2 pts NQ / +0.5 ES in 2019-22 and 2023-24; 2010-18 turns negative at +1 for
  most. weak_day_long is already negative in 2023-24 (−1.25) before stress.
- H. Bootstrap 2019+ at 1 micro per trade: single edges lose a year 0.5 % (gor) to 23 % (weak_day_long); the sum of all nine:
  median +$18.3k/yr, 5th pct +$5.5k, P(losing year) 0.8 %, max drawdown median $7.6k / 95th $11.0k (2019+ only — the edges are
  ≈ 0 in 2010-18, so this is the good-era picture).
