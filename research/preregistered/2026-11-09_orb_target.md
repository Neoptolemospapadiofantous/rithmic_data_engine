# Targets on ORB 15 gap side (2026-11-09)

Founder: "can we incorporate a target into our strategy". Program `research/programs/orb_target.py` (read-only), written before results.

Base: ORB 15 gap side, midpoint stop, hold to 15:55 (orb_new.py cell that passed 2026-11-08; trades out/orb_new_15_hold1555.csv),
1 trade a day, earnings mornings skipped. Same entries and stop in every variant; only the exit changes.

Targets T (distance from the entry): 1R / 2R / 3R (R = entry − stop); 1× / 2× the opening range; 0.5 / 1.0 ATR14; model q50
favourable excursion to the close and to 60 min (bias_features.py inputs at the entry minute, HistGradientBoosting quantile 0.5,
trained walk-forward on the 15-min decision grid of earlier years only; settings as in 2026-11-09_bias_target.md).
Modes: full exit at T; half at T + rest held to 15:55 (stop unchanged); half at T + rest stop to break-even.
Bar rules as orb_new.py: entry bar checks the stop only; stop and target in one bar → stop; 15:55 exit at that bar's open.
Check: "no target" must reproduce orb_new's points trade for trade.

Periods 2015-19 and 2020-26 (models need 5 training years). Cost 0.25 pt a round trip a contract (also shown at 1.0).
Reported on all ORB trades and on the 10:00 path-agree subset (descriptive — that split is not tested here).

PASS (a variant replaces hold): ≥ +0.03 R a trade above hold in BOTH periods on all trades, and the pooled paired difference t ≥ 2.
27 variants are tried, so a single marginal pass is weak evidence; a family (same target, several modes) passing is stronger.
Prior: holding beat 1× / 2× range on this cell (orb_new 2026-11-08) and beat every trail / 2R on the VWAP book; expect hold to win.

## Result (2026-11-09, out/orb_target.txt) — FAIL: 0 of 27 variants beat holding to 15:55
Reproduction check exact (1,693 trades, 0 differ from orb_new). Hold: +0.232 R (2015-19) / +0.222 R (2020-26), win 28 %,
$17.8k/yr on 1 NQ 2020-26. Every fixed target (1-3R, 1× range, model q50 close / 60m) is WORSE than hold in both periods,
most with t ≤ −2.6 (taking profit early cuts the few big trend days that pay for the 72 % losers). Closest: 1.0 ATR full
exit −0.016 / +0.027 R (t 0.5) and 2× range / 0.5 ATR half + break-even (−0.01 to −0.02) — indistinguishable from hold, not
better. The calibrated model target is among the worst (−0.17 / −0.12 R full exit): knowing the typical move does not help when
the profit sits in the tail. Path-agree days carry the result under every exit (hold +0.74 / +1.08 R). Bias rerun after the
bias_features.py refactor: output identical to the earlier run.
