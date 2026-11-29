# The Volatility-Volume-Gap (VVG) day classifier on NQ 2010-26 (pre-registered 2026-11-29, before any run)

Founder: "check online to see ideas" → "yes test 1 and 3". Test 3 (late-day forced flows as one hypothesis) is NOT re-run: it was
already tested on 2026-11-03 (`2026-11-03_late_flow_family.md`, FAIL).

## Source
Mesfin, "A Validated Volatility-Volume-Gap Classifier for Regime Identification in MNQ Intraday Data", arXiv 2605.11423 (v3). On 947 MNQ
days 2021-25 (5-minute bars) the classifier picks 40 days (4.4 %); 77.6 % of them reverse from their intraday peak before the close (mean
giveback 11.73 pts); path = drift through the morning, peak 14:00-15:30, late reversal. All eight of the author's trading rules FAIL; the
close fade (15:30) failed only on sample size (< 30 trades). Our history is ~4× longer, so the sample-size failure can be tested.

## Classifier (the paper's appendix, unchanged)
For session D (from the 61st session on): r1 = |close at 09:55 bar end (= the 10:00 price, last 1m close of 09:59) − open 09:30| ÷ open
09:30; gap = |open 09:30 − prior session's 15:59 close| ÷ prior close; vol_dev = (first 5-minute bar volume 09:30-09:34 − mean of the
prior 20 sessions' first-bar volume) ÷ their std. VVG day = all three above the 66.7th percentile of their OWN values over every prior
session (expanding window, D excluded). Data: NQ 1m `edge_lab_live/cache/NQ.csv` (volume column), full RTH sessions only.

## Trades (all known at entry; one trade per VVG day per rule; side from the day's move so far)
- R1 close fade: at 15:30, side = − sign(15:29 close − 09:30 open); market at the 15:30 open, exit at the 15:55 close.
- R2 afternoon fade: the same at 14:00 → exit 15:55.
- R3 morning continuation: side = sign(10:00 price − 09:30 open); market at the 10:00 open, exit at the 14:00 open.
No stop, no target (the paper's close-based rules). Cost 0.25 pt + 1 tick on entry and exit (the $5 rule + slippage).

## A rule passes when ALL hold
1. ≥ 60 VVG trades in P1 (2010-07 → 2020-12) and ≥ 30 in P2 (2021-01 → last session).
2. Mean net > 0 in P1 and in P2.
3. VVG days beat the same rule on non-VVG days (mean net VVG − non-VVG > 0) in P1 and in P2 — the reversal is not just what every
   afternoon does.
4. Random-side control on the VVG trades, full period: one-sided p of the mean net ≤ 0.05 (5,000 draws, seed 20261129) after Holm over
   the 3 rules.
VERDICT: PASS (rules …) if any passes, else FAIL. A pass earns a forward record; no plan change.

## Printed without a verdict
VVG days a year and share of sessions; overlap with the 10:00 momentum signal days and the gap-retest days; the peak-reversal description
(share of days whose 15:55 close is ≥ 0.25 ATR below the intraday peak in the morning's direction, VVG vs other days — the base rate the
paper does not give); per-year mean net for R1; P2 split 2021-24 / 2025-26.

Program research/programs/vvg_classifier.py → out/vvg_classifier.txt. One run.
