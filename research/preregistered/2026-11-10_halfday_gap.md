# Gap after a half-day: measure against the half-day close or the previous full session? (pre-registered 2026-11-10)

Founder: "test all" (open item from the /flags review). Program research/programs/halfday_gap.py → out/halfday_gap.txt.
Written BEFORE the run; never edited after (dated addenda only).

## Code today (read 2026-11-10)
Engine TrendStrategy (src/execution/trend_strategy.hpp:894-907, kFullRthLastMod 15:30 at :3609), the replay (research/programs/wick_flag_replay.cpp feeds
RTH bars to the same engine) and research (src/research/bars.hpp Day::ok, ≥ 350 RTH bars) all use the LAST FULL session as the prior day —
an early close (RTH ends 13:00 / 13:15) is skipped. The /flags page (bot ui/routers/wickflags.py `_context`) uses the last day with a 15:59 bar
(the same days, except a full day missing its 15:59 bar).

## Sessions
Half-day H = an RTH session (09:30-15:59 ET bars present) whose last RTH bar is before 15:30, with ≥ 60 RTH bars. Test session T = the next
session with a full RTH. NQ + ES 1m, data/edge_lab/cache, 2010-07 → 2026-11.

## Definitions
F = full: prior close = last full session's close (current code). H = half-day close (H's last RTH bar close).
Gap side = sign(T 09:30 open − prior close).

## Measures (description — the sample is ~4 sessions a year)
1. How often the gap side differs between F and H.
2. Which definition "the market follows": signed T return 09:30 open → 15:55 close in the gap direction (ATR units), and the ORB15 gap-side
   trade (09:30-09:44 range, stop order 1 tick past the range on the gap side, stop = range midpoint, hold to 15:55, $5/contract), under F and H.
3. Arm F (research/programs/out/flags_abkcfg_trades.csv, built with F): its result on T sessions, split by whether F and H agree.
Decision rule (fixed now): recommend H if, on the sessions where the two sides differ, H's direction return and ORB15 result are both better
than F's on NQ AND ES; otherwise keep F (no change). A recommendation, not a pass: the sample cannot prove an edge.
