# Liquidity levels × gaps (pre-registered 2026-11-10)

Founder: "levels of liquidity. it seems like it likes hitting those levels. and combine that with the gaps".
Follows research/preregistered/2026-11-10_level_reach_model.md (PDH/PDL/ONH/ONL/VWAP/round numbers are touched no more
often than blank prices at the same distance; which side first = distance only). This test adds swing-based liquidity
and the gap interaction. Program research/programs/liquidity_gap.py → out/liquidity_gap.txt. Written BEFORE the run;
never edited after (dated addenda only). Research only.

## Data
1-minute NQ and ES, data/edge_lab/cache (bar START as New-York wall clock), 2010-07 → 2026-11. RTH day matrices from
bias_features.load (09:30-15:59, days with ≥ 300 bars, ATR14 of RTH true range known before the open). Periods:
2010-19, 2020-26, 2025-26 (NQ); ES 2010-26 (and per period, reported). Tick 0.25 both. Cost $5 per contract round trip =
NQ 0.25 pt, ES 0.10 pt.

## Liquidity levels (known at the decision time only)
- Swings on 5-minute bars (fractal 3/3) and on 15-minute bars (fractal 5/5), built on the continuous 24-h stream: a swing
  high = bar high strictly above the n bars on each side; it exists only once the n-th bar after it has CLOSED
  (confirmation lag). Window: swings formed from the prior RTH open (09:30 of the previous trading day) onwards — prior
  session, overnight, today so far.
- Untaken: no 1-minute bar since the swing bar has reached it (high ≥ level for a swing high, low ≤ level for a low).
  An untaken swing high is therefore above price, an untaken low below.
- Equal highs / lows (EQ): two or more untaken swings on the same side within 0.03 ATR of each other → one EQ level at the
  outermost price of the cluster. Swings not in a cluster = SINGLE (type 5m or 15m; a price that is both counts as 15m).
- Session extremes (SESS, reference group): PDH / PDL (untaken since the prior 16:00), ONH / ONL (untaken since 09:30).
- Gap fill = prior RTH close.
- Distances in ATR from the decision price P (close of the bar before the decision); kept 0.05 < |d| ≤ 1.5.

## Decision points
Every 15 min 09:45 → 15:30 ET (24 points/day); bars before the decision only. Founder hours (09:45-11:30 and 15:00-15:30
decisions) reported separately; PASS is judged on all decision points.

## Controls
- Matched blank prices (primary): the same day, same decision time, same side: a grid of prices at distance 0.05 → 1.5
  ATR (step 0.025) with no liquidity level (any group, untaken swing, EQ, SESS) and no PDH/PDL/ONH/ONL/prior close within
  0.05 ATR. Liquidity vs blank compared within 0.05-ATR distance bins × side × decision time and standardised to the
  liquidity rows' mix (direct standardisation).
- Secondary blank ("virgin"): the same grid restricted to prices beyond today's high / low so far (never traded today),
  reported only.
- Look-ahead / bug controls: (a) SHIFTED levels — every liquidity level moved 0.2 ATR further from price must behave like a
  blank (difference ≈ 0); (b) SHUFFLED — liquidity / blank labels shuffled within bins must give ≈ 0. A large effect that
  survives either control = a bug, not a result.
- Q3 uses OTHER-DAY twins (same-day blanks at the same distances are the levels themselves): for each liquidity pair on
  day i, 5 random gap days of the same period, same gap sign and same gap-size bucket, same decision time; the twin
  prices are P_j ± the same ATR distances.
- Uncertainty: day-block (Poisson) bootstrap, 400 resamples, 95 % CI.

## Questions and PASS
Q1 magnet: P(touch within 30 / 60 min / by 15:55) for liquidity (SINGLE + EQ pooled) vs matched blank. PASS = at the
   60-min horizon (primary; 30 min and close reported) liquidity − blank ≥ +3 percentage points with the 95 % CI excluding
   0 in NQ 2010-19, 2020-26 and 2025-26, and ES 2010-26 confirms (≥ +3 pp, CI excludes 0).
Q2 type: the same test per type — EQ, SINGLE 5m, SINGLE 15m, SESS — at 60 min. Same PASS per type.
Q3 gap: gap days |gap| ≥ 0.1 ATR (gap = 09:30 open − prior close). Nearest liquidity above and below (any group, within
   1.5 ATR): P(the gap-side one is reached first by 15:55), ties / neither excluded, vs the same probability for the
   other-day twin prices at the same distances. PASS = liquidity − twin ≥ +3 pp, CI excludes 0, in all three NQ periods and
   ES. Also reported: P(gap fill touched) by gap size (0.1-0.25 / 0.25-0.5 / 0.5-1 / > 1 ATR) × decision time while the gap
   is still open, and whether an untaken liquidity level BETWEEN price and the prior close changes P(fill by 15:55)
   (matched on distance-to-fill bin and decision time; same ≥ 3 pp / CI / all-periods / ES rule).
Q4 after the sweep: a liquidity level (SINGLE + EQ) is taken = a 1-minute bar trades ≥ 1 tick through it, after the
   decision it was first seen at, at or before 15:55 − horizon. Entry = close of that bar; outcome = points in the sweep
   direction (continuation) after 15 / 30 / 60 min. Same for blank grid prices (first crossing ≥ 1 tick). Reported: mean
   continuation liquidity vs blank (standardised by take hour). As a trade: the direction (continuation or reversal) is
   fixed by the sign of NQ 2010-19's mean at 30 min (primary horizon); net = direction × outcome − cost. PASS = net > 0
   with t ≥ 3 (day-clustered) in 2010-19, net > 0 in 2020-26 and 2025-26, ES net > 0.

## Multiple testing
About 20 headline cells (Q1 3 horizons, Q2 4 types × 3 horizons, Q3 2, Q4 3). Roughly one would show |t| ≥ 2 by chance;
the all-periods + ES rule is the bar.
