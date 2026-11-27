# 2026-11-08 — Higher-timeframe context for the 1m gap-side wick flag (arm D, 1m only) — KEY mtf (written before the run)

Question: does context from a higher timeframe, the day's structure or ES, known BEFORE the entry, pick the better 1m wick
flags? Only the 1m chart (wf_tfs "1"), arm D otherwise (gap side, stop 1 tick past the wick candle, target = the pole, flat
15:55, one position, stop once green, ≤ 5 a day).

## Baseline
`wick_flag_replay` on scratchpad cft1.json (09:45-11:00 registrations, primary) and cft1_930.json (09:30-11:00, secondary).
1 NQ, P&L = pts × $20 − $5 (0.25 pt cost). R per trade = (pts − 0.25) ÷ |entry − stop|.

## How a filter is applied (fixed)
A SUPERSET export is made with the same config but wf_green_stop false, max_daily_trades 50, daily_loss_limit −1e9 (every flag
the strategy would trade one-at-a-time; the strategy's own ≤ 5 flags per chart still applies). A variant drops the flags that
fail its condition, then re-runs the day's sequencing in trade order: stop once the day's closed P&L is > 0 (on the replay's
own usd column, as the strategy does), ≤ 5 trades, no entry once the day's usd ≤ −300. Unfiltered, this must reproduce the
baseline export exactly (checked and reported). Approximation stated up front: a flag skipped by a filter cannot free time for
a flag that formed while it was open (the bar replay never saw that flag) — this can only understate a filter.

Variant 3 (first pullback) is ALSO run exactly with the strategy's own `wf_first_pb: true` (no approximation); that run is the
judged one for V3.

## Information set
Every condition uses only 1m bars that STARTED before the entry bar (entry bar = the minute shown in the export; bar epoch =
bar start, ET wall clock). Higher-timeframe bars are built from those 1m bars and only COMPLETED bars are used.

## Variants (5 primary, frozen)
- V1 5m STRUCTURE: 5m bars from 18:00 ET the previous evening; swing high/low = fractal with 2 bars each side, confirmed
  only when the 2 right-side bars are complete before the entry. LONG kept iff the last two confirmed swing highs are rising
  AND the last two confirmed swing lows are rising (HH + HL); SHORT mirrored (LH + LL). Fewer than two swings of either kind →
  dropped.
- V2 15m STRUCTURE: identical on 15m bars.
- V3 FIRST PULLBACK: `wf_first_pb: true` — only the first flag of the leg (no earlier same-side flag since the session
  low/high). Post-hoc version also reported (first superset flag of that side since the session's extreme, for the control).
- V4 BREAKOUT DAY: LONG kept iff the session high from 09:30 up to the bar before the entry (the 09:30 open included) is
  ≥ the prior RTH session's high (09:30-16:00); SHORT iff the session low ≤ prior RTH low.
- V5 ES AGREES: at the last completed ES 1m bar before the entry, ES close > ES 09:30 open AND > ES session VWAP from 09:30
  (typical price × volume) for a LONG; mirrored for a SHORT. Missing ES data → dropped.

Secondary (reported, not judged for the Holm family): every variant also on the 09:30-start config; V3 at 09:30 is the
specific "first pullback after the opening drive" read asked for.

## Periods
Discovery 2010-07-01 → 2019-12-31; confirmation 2020-01-01 → 2026-11-07. Definitions do not change between periods.

## Statistics
Per period: trades, win %, $ on 1 NQ, $/year, R per trade; DIFFERENCE vs baseline = per-day (variant $ − baseline $) over
every day with a baseline or variant trade; t = mean ÷ (sd ÷ √n). Holm across the 5 primary variants on the confirmation
one-sided p (normal approx).

CONTROL (trend-day check): for every superset flag, a random-timing twin on the SAME day — a market entry at the open of a
random 1m bar 09:45-10:59 (09:30 for the secondary), same side, same stop and target distance in points, path stop/target/
15:55 on 1m bars (stop first when both in one bar), condition evaluated at the twin's own entry time. Seeds fixed (20261108).
Filter uplift on twins = mean R of twins kept − mean R of all twins; on flags = mean R kept − mean R all (superset).

## PASS rule (fixed)
A variant PASSES only if ALL hold: (1) confirmation per-day $ difference > 0 with t ≥ 2 OR Holm-adjusted p < 0.05;
(2) discovery per-day difference > 0 (same sign); (3) $/year in confirmation not below baseline (already implied by (1));
(4) the flag uplift in R exceeds the same-day twin uplift in confirmation (the filter is not just picking trend days).
Otherwise FAIL. ≤ 5 variants judged; nothing else adopted from this run.

## Results
(appended after the run)

## Amendment (2026-11-08, after the first run, BEFORE the other-day control was computed)
The pre-registered SAME-DAY random-timing twin carries look-ahead: its side is the side of a flag that formed later that day,
and a flag needs the session to have already moved that way (known trap, research memory "twin look-ahead"). In the first run
same-day twins earned +0.85 R per trade on the flag's side and −0.49 R on the opposite side — direction known from the future,
not an edge. Control (4) is therefore judged on an OTHER-DAY twin instead: for each superset flag, 3 random other RTH days
within ±365 days, entry at the open of the same clock minute, same side, same stop and target distance in points, the
condition evaluated on that day at that minute (seed 20261108 + 1000). The same-day table is still printed, marked not judged.
Criteria (1)-(3) are unchanged; the first run already showed (1)/(2) failing for every variant, so this amendment cannot
turn any variant into a PASS.

## Results (run 2026-11-08, programs/flagimp_mtf.py → out/flagimp_mtf/report.txt) — ALL FAIL
Check: the unfiltered superset, re-sequenced with the day rules, reproduces the baseline export exactly (989 / 989 trades at
09:45, 1072 / 1072 at 09:30). Baseline 09:45, 1 NQ: 2010-19 571 trades, 17.2 % win, +$8,285 ($872/yr), +0.155 R;
2020-26 418 trades, 17.2 %, +$49,265 ($7,192/yr), +0.440 R.

| variant (09:45) | 2010-19 n / $ / R | Δ$/day, t | 2020-26 n / $ / R | Δ$/day, t | other-day ctrl net (conf) | verdict |
|---|---|---|---|---|---|---|
| V1 5m HH/HL | 249 / +1,575 / 0.124 | −14.7, −1.77 | 198 / +31,980 / 0.587 | −52.7, −1.13 | +0.141 | FAIL |
| V2 15m HH/HL | 225 / +7,560 / 0.424 | −1.6, −0.21 | 171 / +14,545 / 0.197 | −105.9, −2.35 | −0.340 | FAIL (sign flips: +0.22 R uplift 2010-19, −0.22 R 2020-26) |
| V3 first pullback (wf_first_pb, exact) | 514 / +6,495 / 0.102 | −3.9, −1.30 | 376 / +48,470 / 0.470 | −2.4, −0.16 | +0.096 | FAIL |
| V4 breakout day (past PDH/PDL) | 453 / +8,605 / 0.219 | +0.7, +0.16 | 338 / +37,805 / 0.449 | −34.9, −1.24 | −0.059 | FAIL |
| V5 ES agrees (above open + VWAP) | 527 / +9,075 / 0.205 | +1.7, +1.05 | 391 / +43,985 / 0.412 | −16.1, −1.03 | −0.208 | FAIL |

09:30 start (secondary): same picture. V3 first pullback is the closest — 2020-26 +$730 (+$2.1/day, t +0.15, 402 trades,
+0.521 R vs +0.452) but 2010-19 −$1,780 (t −1.26). V1 −2.08 t in 2010-19; V2 −2.59 t in 2020-26; V4/V5 ≈ 0 in 2010-19 and
negative in 2020-26. No variant improves both periods; every one lowers 2020-26 $/year (Holm p = 1.0 for all).
Side read: the pre-registered same-day twin earned +0.85 R on the flag's side and −0.49 R on the other — the look-ahead the
amendment describes. Other-day twins earn ≈ 0 R (−0.00 / +0.04), so the flag's +0.19 / +0.39 R is not a day-of-week/minute
artefact. Arm D unchanged; higher-timeframe structure, first pullback, breakout day and ES agreement are closed for the 1m flag.
