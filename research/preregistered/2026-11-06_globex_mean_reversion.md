# 2026-11-06 — Overnight (Globex) mean reversion, to the flags' standard (written before the run)

Founder: "what about trading mean reverse at globex" → "but not as accurately as the flags and the other strategies" (= test it with the
same rigour: 16 years, real cost, random controls, eras, a second market, fixed rules). Read-only; research/programs/globex_mr.py.
Known going in: the 33-session night grid (data/night/report.md, config/night_fleet.json) showed Tokyo-hours bounce variants 63-69 %
profitable (too few sessions to mean anything); 2026-10-19_behavior_per_session.md: Asia crosses VWAP 9× a session, 73 % of prior-
session high / low breaks come back within 30 min, but VWAP is no magnet and overnight direction rules were coin flips.

## Data and simulation
NQ and ES 1-minute bars (data/edge_lab/cache, ET wall clock, 2010-07 → 2026-11-05), ATR = edge_lab's 14-session ATR
(inputs_20261106/nq_atr_edge_lab.csv for NQ; the same rule from the ES bars). Sessions: ASIA 18:00-01:59, LONDON 02:00-09:29.
5-minute bars from the 1-minute bars. Signal on a 5-minute close; entry at the next 1-minute open; stop / target checked on 1-minute
highs / lows (both in one bar → the stop); exit at the session's last close if neither. One trade per session per rule (the first).
Cost: 1.36 pts round trip + 0.5 pt on a stop exit. Judged in R (net ÷ stop distance) TWO ways — cost in that day's real points
(cost ÷ stop pts) and at today's scale (cost ÷ (stop × 307 ÷ ATR)) — a rule must pass on BOTH (the stricter decides; feedback: the
ATR-scaled cost once hid the cost ~5×).

## Rules (fixed now — no parameter is tuned)
MR1 VWAP BAND FADE: session VWAP and volume-weighted SD from the session start; from 60 min into the session, a 5-min close beyond
  VWAP ± 2 SD → fade. Target = VWAP at the signal; stop = the same distance on the other side (1:1).
MR2 OPENING-RANGE FADE: OR = the session's first 60 min. Later, a 5-min bar that traded beyond the OR and CLOSES back inside → fade.
  Target = OR midpoint; stop = 1 tick beyond the extreme since the OR. Signals up to 60 min before the session end.
MR3 PRIOR-SESSION EXTREME FADE: prior session = NY RTH 09:30-15:59 for ASIA, ASIA for LONDON. Price trades beyond its high (low) and a
  5-min bar closes back inside within 30 min of the first break → fade. Target = the prior session's midpoint; stop = 1 tick beyond
  the extreme since the break.

## Controls and decision
Random-entry twin per trade: 200 draws — a random OTHER session of the same year (no same-day look-ahead), the same minute into the
session, the same direction and the same stop / target distances in ATR units. 6 tests (3 rules × 2 sessions), Bonferroni → p ≤ 0.0083.
PASS (per rule × session): net R > 0 in 2010-18, 2019-22 AND 2023-26 under BOTH cost views; pooled t ≥ 3 (the readiness standard's
strength bar); the rule beats its random twin by ≥ +0.10 R per trade with one-sided p ≤ 0.0083; and ES has the same sign 2019-26.
A pass is a candidate for a paper variant (night fleet) and the readiness standard (docs/readiness_standard.md), nothing more.

## Results
(appended after the run)
Run 2026-11-06 as written (research/programs/globex_mr.py → out/globex_mr.txt; NQ + ES 2010-26, 200 twins per trade). **All six FAIL.**
Net R per trade 2019-26, NQ, real cost / today scale: ASIA MR1 −0.17·−0.12 / −0.10·−0.09 (2019-22·2023-26 real), MR2 −0.33·−0.30,
MR3 −0.03·+0.02; LONDON MR1 −0.12·−0.09, MR2 −0.23·−0.19, MR3 −0.24·−0.16. ES negative everywhere at real cost.
What the twins say: the fade DIRECTION is slightly better than a random entry in most cells (rule − twin +0.02 to +0.19 R; best ASIA
MR3, the prior NY high / low fade, +0.19 R, p 0.010 — just short of 0.0083, and it is still ≈ 0 R after cost in 2019-26). Overnight
moves are small against NQ's cost: stops of a few points make 1.36-1.86 pts of cost 0.1-1.0 R per trade, which no fade covers. The
33-session night grid's Tokyo "bounce" result does not survive 16 years at real cost.
