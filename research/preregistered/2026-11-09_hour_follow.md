# 2026-11-09 — Follow price inside busy, straight NY hours; limit-order entries; ES leads NQ (written before the run)

Founder: "other ideas where we can predict price on the 1m like a market maker but 1m and try 1-4 trades on the 1h when there is
a lot of volume and price simply follows" → "test all". Program `research/programs/hour_follow.py` (read-only), output
`out/hour_follow.txt` (+ trades CSV). Data: NQ + ES 1m RTH bars 2010-07 → 2026-11 (`bias_features.load`, bars < decision minute only).

Known before this run (research/README.md): single big-volume/big-range 1m bars carry no bias (vol_range_bias, flow_big_bars);
order-flow events at ≥ 5/day = the cost (orderflow_hf); the NY straight FIRST hour does follow through (session_patterns,
+$32/MNQ, PF 1.27); Asia/London first hours lose. This round asks whether the straight-and-busy rule works for EVERY NY hour.

## T1 — straight + busy window → follow (market entry)
Decision minutes (ET): cadence `hour` = 10:00, 11:00, 12:00, 13:00, 14:00, 15:00 (≤ 1 trade an hour, hold to the next hour,
15:00 → 15:55); cadence `quarter` = every :00/:15/:30/:45 from 10:00 to 15:30 (≤ 4 trades an hour, hold 15 min).
Signal at decision minute k from the last L minutes (bars k−L … k−1): move = c[k−1] − c[k−L−1];
straightness eff = |move| / Σ|Δc| over the window; busy = window volume ÷ the same clock window's mean over the prior 20 sessions.
Trade in the move's direction at bar k's open when eff ≥ e, busy ≥ v, |move| ≥ m × ATR14 (daily, prior sessions).
Stop = the window's opposite extreme (± 1 tick); stop checked from bar k on (stop and exit in one bar → stop); exit at the
hold end's open. Cadence `hour`: ≤ 4 trades a day (first four qualifying decisions). Cadence `quarter`: up to 4 an hour (one per
decision), no daily cap. Holds end at the next decision minute, so trades never overlap. Earnings mornings not excluded (no prior reason here).
Grid: L ∈ {15, 30} for `hour` (36 cells), L = 15 only for `quarter` (18 cells) → 54 cells, e ∈ {0.35, 0.5, 0.65},
v ∈ {0 (off), 1.25, 1.75}, m ∈ {0.05, 0.10}.
Cost: NQ 1.5 pts a round trip (as vol_range_bias), stress 3.0; ES 0.5 / 1.0. R = net pts ÷ (|entry − stop|).

Walk-forward: each test year 2014 → 2026 trades the cell with the best net R/trade over the previous 4 years (≥ 60 trades;
none positive → stand aside; both cadences compete in one pool). Controls on the walk-forward trades: (a) UNFILTERED follow — same decision minutes, every
qualifying |move| ≥ m, no eff/busy filter; (b) RANDOM DIRECTION — same trades, coin-flip side (1,000 draws); (c) OTHER-DAY
TWIN — same decision minute and side on a random other session (no same-day twins: look-ahead, memory 2026-10-26).

T1 PASS (all): walk-forward pooled 2014-26 net R/trade > 0 with t ≥ 2.0 at 1.5 pts; both 2014-19 and 2020-26 > 0; beats
the unfiltered follow by ≥ +0.05 R/trade; beats ≥ 95 % of random-direction draws; beats the other-day twin; the most often
chosen cell net > 0 on ES 2014-26; still > 0 at 3.0 pts; ≥ 30 trades a year.

## T2 — the same T1 signals, entered with a resting limit (market-maker style)
Limit at a retrace of f × |move| from c[k−1] toward the window's start, f ∈ {0.25, 0.5}, working from bar k until the
hold end − half the hold (hour: 30 min; quarter: 7 min). Fill only if price trades THROUGH the limit by ≥ 1 tick (a touch is not a
fill). Same stop and exit. Cost on fills 1.0 pt (no entry slippage), stress 2.0. Unfilled signals score 0.
T2 PASS: on the T1 walk-forward signals, total net points per SIGNAL (missed trades = 0) beat the market entry in both
2014-19 and 2020-26, paired t ≥ 2.0, still ahead at the 2.0 / 3.0 stress costs. Report fill rate and the net of the
missed trades (what the market entry earned on the signals the limit missed).

## T3 — ES leads NQ on busy minutes
Every minute k from 09:45 to 15:50 where both NQ and ES 1-min volume (bar k−1) ≥ v × that clock minute's 20-session mean,
v ∈ {1.5, 2.0}: lead = ES move over the last j minutes ÷ ES ATR − NQ move over the last j minutes ÷ NQ ATR, j ∈ {1, 2, 3}.
Prediction: NQ return over the next h minutes (h ∈ {1, 3, 5}, from bar k's open) has the sign of lead.
IC = Spearman(lead, NQ fwd) per year. Trade: |lead| above its 90th percentile over the previous 4 years → NQ in ES's direction
at bar k's open, hold h minutes, no stop, ≤ 4 trades an hour, one at a time; cost 1.5 pts.
T3 PASS: for the walk-forward-chosen (j, h, v) cell (best previous-4-year net), IC > 0 with t ≥ 3 over the years in BOTH
2014-19 and 2020-26, and net pts/trade > 0 in both periods at 1.5 pts. (ES has 1-minute bars only, so this is a coarse test; a
lead faster than a minute is invisible here. Expect FAIL: index futures arbitrage each other in milliseconds.)

## Counting
54 (T1) + 108 (T2 = T1 × 2 retraces) + 18 (T3) cells are looked at; walk-forward selection and the controls carry the multiple-testing load. A pass is
RESEARCH-READY at most (readiness standard R1-R4); live needs the rest of the standard.

## Result (2026-11-09, programs/hour_follow.py → out/hour_follow.txt, out/hour_follow_t1_trades.csv) — T1 FAIL, T2 FAIL, T3 FAIL
Fixed BEFORE any result was read: the first run crashed at L = 30 from 10:00 (window start index −1), and the limit sim read
c[d, k−L−1], which at that index wraps to the same day's 15:59 close (look-ahead). Window start is now the 09:30 open when the
window begins at the open; stop extremes use bars from max(a−1, 0). No grid, rule or bar was changed.
T1: in-sample map is negative in 2010-13 and 2014-19 for nearly every cell, mildly positive in 2020-26 only. Walk-forward
pooled 2014-26 n = 694 (53/yr) R +0.005, t 0.20 (bar t ≥ 2: FAIL); 2014-19 −0.060 (FAIL), 2020-26 +0.032; +2.2 net pts/trade.
At 3.0 pts the walk-forward stands aside 2014-21 and pooled is +0.004 (t 0.10). Controls PASS but on a zero base: beats the
unfiltered follow by +0.064 R, beats 99.9 % of random-direction draws, beats the other-day twin (−0.199). ES most-chosen cell
−0.003 R at 0.5 pt (FAIL). By hour: 10:00 +0.04, 11:00 +0.08, 15:00 +0.14, midday 12-14 negative — the straight-and-busy read
only works where the known first-hour / last-hour effects already live. The quarter-hour cadence (up to 4 an hour) loses in
every cell and period.
T2: f = 0.25 fills 59 %, +0.19 pts/signal over market at 1.5/1.0 (t 0.14), 2020-26 −0.83 (FAIL); f = 0.5 fills 29 % and loses
(−2.34, t −1.25). The signals the limit misses are the best ones (market earns +24 / +16 pts on them) — adverse selection.
T3: IC within ±0.009 in every cell, no |t| ≥ 1.8; no cell positive in any training window → no trades. As expected at 1-min
resolution.
Reading: inside NY, "busy + straight → follow" is not an edge at 1-4 trades an hour; the filter beats random only by avoiding
the worst trades. Closed — do not re-run with new thresholds.
