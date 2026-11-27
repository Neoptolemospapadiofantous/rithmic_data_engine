# RTY as a third, untouched market for the book setups (pre-registered 2026-11-11, before any RTY run)

Founder: "more tests". Every earlier pre-registration has a result. This one uses data already paid for (Databento
`rty_1m`, RTY.c.0 1m bars 2017-07-10 → 2026-11-09, quality checked 2026-11-10: clean).

## Question
Do the setups the book is built on hold on the Russell 2000 future? No rule, parameter or filter was ever chosen on RTY.
Seen so far on RTY: only the 10:00 path-direction rule (+2.1 bp, not confirmed, 2026-11-10) and the M1 fear-day book
(2026-10-12, PF 1.35 2019-26). Nothing about the setups below.

## Setups (spec unchanged except symbol / confirm / cost / dates)
weak_day_long, monday_long, so_cascade, cascade_noon, strong_open, gap_or_retest, gap_breakout, bdh_opt, flag5_trend
(the 2026-11-02 scorecard's RESEARCH-READY NQ setups + the book's weak-day / Monday / cascade-noon legs). 10th: none.

## Method
`build-exp/edge_lab run` with `symbol: "RTY"`, `confirm: "ES"`, `cost: {"RTY": 0.1}` (= $5 per contract, $50/pt),
`from 2017-07-10`, no `to` (RTY was never seen, so all of it is out-of-sample; the walk-forward still re-selects only
inside each spec's own parameter grid, as on NQ). RTY cache = scratch copy of the Databento file in edge_lab's
CSV format (epoch, o, h, l, c, v, 0), macro / events / releases / fomc linked from the real cache. The real cache is
not touched. Weak-day / VIX inputs are the shared regime files.

## Verdict rule (fixed now)
Per setup: CONFIRMS = walk-forward net R/trade > 0 after cost AND t ≥ 2.0 on RTY. SAME SIGN = net > 0, t < 2.
FAILS = net ≤ 0. A t > 10 means a bug. Book-level line: how many of the 9 confirm. Expected by luck alone with no
edge: ~0.2 of 9 confirm (one-sided 2.3 % each); with real NQ edges that transfer, most should at least keep the sign.
No setup is promoted or changed on this result alone; it feeds the R6 (second market) evidence.

## Result 2026-11-11 (after the run; rules unchanged)
First run INVALID (my error): the RTY cache was written in UTC epochs, but edge_lab's cache is ET wall-clock epochs, so
"09:30" was 04:30-05:30 ET (strong_open fired 17 times in 9 years). Rebuilt in ET wall-clock, re-run; only that run counts.
Walk-forward on RTY 2018-26, $5/contract (0.10 pt):

| setup | trades | net pts/trade | t | 2019-22 | 2023-26 | verdict |
|---|---|---|---|---|---|---|
| bdh_opt | 766 | +0.95 | 1.92 | +1.38 | +0.29 | SAME SIGN |
| weak_day_long | 310 | +1.86 | 1.13 | +2.36 | +1.68 | SAME SIGN |
| gap_or_retest | 704 | +0.52 | 0.99 | +0.44 | +0.54 | SAME SIGN |
| strong_open | 710 | +0.44 | 0.84 | +1.32 | −0.84 | SAME SIGN |
| monday_long | 216 | +1.01 | 0.73 | −1.11 | +2.23 | SAME SIGN |
| gap_breakout | 711 | +0.24 | 0.49 | +0.83 | −0.69 | SAME SIGN |
| cascade_noon | 1760 | +0.03 | 0.10 | +0.11 | −0.20 | SAME SIGN |
| so_cascade | 1442 | 0.00 | 0.00 | +0.36 | −0.53 | FAILS |
| flag5_trend | 136 | −0.87 | −0.90 | −0.74 | −1.19 | FAILS |

**0 of 9 confirm (t ≥ 2); 7 keep the sign, 2 fail.** 7/9 positive by luck alone ≈ 9 % (coin-flip signs) — weak support,
not confirmation. Only gap_or_retest and weak_day_long are positive in BOTH eras. The cascade (the book's core leg) is
≈ 0 on RTY, and positive 2019-22 / negative 2023-26 for the two cascades, strong_open and gap_breakout. No setup changes.
