# Level touch → next candle / short-term direction (pre-registered 2026-11-10)

Founder: "as in guess next candle or short term direction based on levels" → "test ideas like that".
Program: research/programs/level_next_candle.py → out/level_next_candle.txt. Written BEFORE the run; not changed after.

## Data and hours
1-minute NQ and ES bars (data/edge_lab/cache, ET clock), 2010-07 → 2026-11. Only the founder's trading hours:
09:31–11:30 and 15:00–15:50 ET (touch bar inside these; outcome may run up to 15:59).

## Levels (all known before the touch bar)
PDH / PDL / PDC (prior RTH high, low, close), ONH / ONL (18:00 → 09:29 high, low), OPEN (today 09:30 open),
ORH / ORL (09:30–09:44 high, low; usable from 09:45), PHH / PHL (previous clock hour high, low, RTH only),
VWAP (RTH VWAP up to the previous bar), RND (round numbers: NQ every 100 pts, ES every 25 pts).

## Events (first touch of each level per day; for PHH/PHL first touch per hour; RND first touch per number per day)
A touch = the bar's low ≤ L ≤ high while the previous bar's close was strictly on one side (the approach side).
Three event families, each with its own fixed hypothesis:
- TOUCH   any first touch → BOUNCE (price goes back to the approach side)
- REJECT  touch bar closes back on the approach side with the wick through L ≥ 50 % of the bar range → BOUNCE
- BREAK   touch bar closes through L by ≥ 1 tick → CONTINUATION (keeps going through)

## Trade and outcome
Enter at the touch bar close, exit at the close N bars later, N ∈ {1, 5, 15}. Outcome = signed points in the hypothesis
direction minus cost ($5 per contract: NQ 0.25 pt, ES 0.10 pt).
Control (the same idea without the level): every bar in the same hours, direction = the hypothesis applied to the bar's own
last 5-bar move (BOUNCE = against it, CONTINUATION = with it), same N, same cost. Report touch − control.

## PASS (all must hold, per level × family × N; 11 levels × 3 families × 3 N = 99 cells)
1. 2010–19 net per trade > 0 and above the control, t ≥ 3 (t of touch − control difference of means);
2. 2020–26 net > 0 and above the control (same sign, no t bar);
3. 2025–26 net ≥ 0;
4. ES 2010–26 net > 0 and above its control.
With 99 cells, ~5 would show t ≥ 2 by chance; t ≥ 3 plus three confirmations is the bar. A pass is a candidate for edge_lab
(walk-forward, random controls, holdout), not a trade.

## Part 2 — candle patterns → next candle (added 2026-11-10 BEFORE its run, after Part 1 returned 0 / 108)
Same data, hours, entry (pattern bar close), exits N ∈ {1, 5, 15}, cost and PASS rules. Patterns on the 1m bar t (direction):
- COLOR1   bar t colour → same colour (continuation)
- RUN3     three same-colour bars → continuation
- ENGULF   bar t body engulfs bar t−1 body, opposite colour → bar t's direction
- INSIDE   bar t−1 inside bar t−2; bar t closes beyond t−1's high (low) → that direction
- BIGBAR   range ≥ 2× the average of the last 20 bars → its direction
- VOLSPK   volume ≥ 3× the last-20 average → bar direction
- CLOSEX   close in the top (bottom) 10 % of the bar range, range ≥ the last-20 average → that direction
- FADE versions of each (opposite direction) are reported as the same row with the sign flipped (net_fade = −net − 2·cost).
Control for every pattern: all bars in the same hours signed by their own colour (continuation) — the pattern must beat it.
