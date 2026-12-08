# Intraday NQ options flow as a read on the day — pre-registered 2026-12-07, BEFORE the data is bought

Founder 2026-12-07: shared a reel (aleksrosme, "Rating of Options Flow Concepts": end-of-day gamma levels "not useful", call /
put walls "mid", live intraday flow "A+", market-maker positioning by strike on top) → "We should test this one".

Already closed and NOT re-run (they are the reel's two LOW ratings, and they failed here too): NQ option walls and dealer gamma
from end-of-day open interest (2026-11-10_nq_options_oi.md); quarterly NQ dealer gamma as a regime on the four plan trades
(2026-11-28, FAIL 0 of 12); the 0DTE split of the setups (2026-11-03). Never tested: options flow DURING the session.

What can and cannot be tested. The reel's top tool (who is the market maker, by strike) needs the exchanges' open-close files;
for Nasdaq products they cover only part of the volume and are not in this purchase — NOT tested here. Its "A+" tool, the live
flow, can be rebuilt from trades: CME publishes every NQ option trade with the aggressor side.

## Data (to buy; nothing is read before this file is committed to disk)
Databento GLBX.MDP3, schema `trades`, every option product CME lists on the NQ future (quarterly, serial, weekly and daily
expiries — the product list is taken from the `definition` schema BEFORE any trade is read, and printed), 2022-05-01 → the last
complete session. Definitions for the same span (owned to 2026-11-09 for the NQ root; the rest bought with the trades).
If the weekly / daily products cannot be bought, the test runs on what CME lists under the NQ root and says so in its first line;
the 0–1 day readings (F01) are then dropped, not replaced.
NQ 1-minute bars: `edge_lab_live/cache/NQ.csv`. Flag list: the live rule's list as `step_ablation.py` builds it.

## The flow number, fixed now
Each option trade is signed for the INDEX: +1 = a call bought or a put sold by the aggressor, −1 = a call sold or a put bought.
Weight = contracts × premium (price × $20). Trades with no aggressor side, spread legs and block / off-book trades are left out
and counted. FLOW(t) = signed weight ÷ total weight from 09:30:00 to minute t (−1 … +1). Two versions: FALL = every expiry;
F01 = options expiring that session or the next. A reading counts only when |FLOW| ≥ 0.10 and at least 200 contracts traded.

## Judged (4)
Flags (the live rule; evaluation from a FRESH start, 20 MNQ, the shared code of `eval_from_962.py`):
1. FALL gate: a flag is taken only when FLOW up to the minute BEFORE its entry points the flag's way; no reading → not taken.
2. F01 gate: the same with F01.
   A gate is RECOMMENDED only if (a) the paired block-bootstrap difference against the live rule (200 calendars, blocks of 20
   sessions, seed 20261207, as `pass_rate_range.py`) has its 5th percentile above 0, AND (b) net R per taken flag is above the
   95th percentile of 1,000 random subsets of the live rule's flags of the same size, AND (c) (b)'s gain holds in each half of
   the period.
Direction (one trade a day at the 10:00 close, the side of FLOW(10:00), exit 15:55, cost 0.25 point + 0.25 slip, no stop):
3. FALL side · 4. F01 side.
   A side PASSES only if net points per trade > 0 with t ≥ 3, positive in each half, AND on the days where it DISAGREES with
   the 09:30 → 10:00 move it wins more points than the move's side (every learned bias so far failed exactly this:
   2026-11-09_bias_target).

Printed, not judged: the count and share of trades left out; FLOW's correlation with the 09:30 → 10:00 move; flags by FLOW
agree / disagree / no reading with counts; each year.

Limits, stated before the run: 4.5 years is one period; the flags number about 70 a year under the live rule, so a gate keeps
perhaps 30–40 a year; today's `pass_rate_range` put ±8 points of noise on any pass rate. A FAIL is the likely outcome.

VERDICT: PASS n of 4 / FAIL 0 of 4. Nothing here changes the bot; a pass is a forward watch, and forward use would need a
live options feed the box does not have.
