# Day-type Markov chain — does yesterday's day type predict today's, and does it sort flags or range breaks? (pre-registered 2026-11-22)

Founder: "check markov chains" · "we have I think choppy, range, trend, slow continuation for each session" ·
"do all tests and markov chain for regime classification". Written before any result was looked at.
Earlier neighbours (research/README.md): HMM / Markov as a flag filter = chance (quant tier list, round 3);
"before the open the day type is not forecastable" (session model, 2026-10-19). This run tests the plain
day-type transition matrix, which those did not.

## Data
NQ 1-minute, hole-filled cache (databento_20261110/edge_lab_filled/cache/NQ.csv, ET wall clock), RTH 09:30–16:00,
sessions with ≥ 350 bars, 2010-07 → 2026-11. Periods: 2010-19 | 2020-24 | 2025-26. ATR14 = mean of the prior 14 RTH ranges.

## Step 0 — labels, frozen (one label per session, from that session's own RTH bars only)
No classifier with the founder's four names exists in the repo. The labels are built from the existing fixed rules of
research/programs/session_stories.py `day_type` (net = close − open, range = high − low, first hour = 10:29 close − open):
- TREND: |net| ≥ 0.6 × range and the close is in the outer 20 % of the range on the net side (session_stories TREND).
- CHOPPY: session_stories REVERSAL (first hour ≥ 0.25 × range one way, close on the other side of the open),
  or |net| < 0.25 × range with range ≥ ATR14 (wide and two-sided).
- RANGE: |net| < 0.25 × range with range < ATR14 (narrow and two-sided).
- SLOW CONTINUATION: the rest (session_stories DRIFT: a net move of 0.25–0.6 × range, or a larger one that does not close at the extreme).
Direction is not part of the state. Second chain, also fixed here: WIDE (range ≥ ATR14) vs NARROW.

## Step 1 — does the ACTUAL day type matter? (not tradable; the ceiling for any prediction)
a. Flags: R per flag (current rule arm F, base exit, $5 = 0.25 pt; the replay's own trade list on the same cache) by the
   day's type. PASS = the same type is best and the same type is worst in all three periods, best − worst ≥ 0.25 R
   in each, counting only types with ≥ 40 flags in the period (2025-26: ≥ 20).
b. Range breaks (the 2026-11-19 box: 20+ minute range, band 0.20 × ATR14, a close outside): the move over the next
   30 minutes in the break's direction, in ATR, by the day's type. PASS = one type has mean > 0 with t ≥ 2 in all three periods.

## Step 2 — does yesterday predict today? (always printed; it is the regime description the founder asked for)
4×4 matrix P(today | yesterday) with counts, per period and overall; the same for WIDE/NARROW.
PASS = chi-square test of independence p < 0.01 in every period AND at least one cell whose probability is ≥ 30 % away
from the column's base rate (ratio ≥ 1.30 or ≤ 0.70) in all three periods, expected count ≥ 20 in each.

## Step 3 — is the prediction tradable? (runs only if 1a or 1b passes AND 2 passes)
Walk-forward: for each day, P(today is the Step-1 best type | yesterday's type) and the base rate, both from prior days
only (≥ 500). A day is PREDICTED GOOD when that conditional probability is ≥ 1.10 × the base rate.
Flags (and breaks if 1b passed) on predicted-good days vs the rest:
FILTER if the rest lose (< 0 R) in all three periods with ≥ 40 flags each; SIZE HINT if the rest trail by ≥ 0.15 R in
all three periods; otherwise read only.

## Fixed
One run. No other label thresholds, no second-order chain, no overnight state, no HMM after seeing the result
(each would be a new pre-registration). The program prints the verdict line itself.
