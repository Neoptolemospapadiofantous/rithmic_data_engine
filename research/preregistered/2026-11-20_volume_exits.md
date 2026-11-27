# Volume as an EXIT on the working legs (pre-registered 2026-11-20, before the run)

Founder: "more tests with volume". Volume as an entry filter is closed on every setup (ledger rows of 2026-11-08, 11-09, 11-19 and
three of today; big volume + range bars as a signal: vol_range_bias / flow_big_bars, no bias). Volume has never been tested as an
EXIT. Exit rules tested before on these legs: VWAP thesis exit, 60-minute stall, level targets / stops, R trails — none used volume.

Program research/programs/volume_exits.py → out/volume_exits.txt. Read-only. Hole-filled NQ / ES 1-minute caches; the existing
edge_lab trade lists of 2026-11-02 (so_cascade, cascade_noon, strong_open, gap_or_retest, gap_breakout, bdh_opt, flag5_trend,
es_cascade, es_gap_or_retest; one trade a day). Checked before writing this (prices only, no outcomes): every trade's entry = the open
of its entry minute and its exit lies inside its exit minute, so an earlier exit is exact — the trade was still open.

## Mechanics
Each rule is read at the close of every RTH minute j from the entry minute to two minutes before the original exit; when it fires the
trade is closed at the open of minute j+1, otherwise the original result stands. First firing only. Cost $5 (NQ 0.25, ES 0.10).
rel(j) = volume of minute j ÷ that clock minute's mean over the prior 20 sessions. Open profit = at the close of minute j.
- X1 CLIMAX WITH: rel(j) ≥ 3, the minute closes in the trade's direction, open profit ≥ 0.10 ATR14 → take the profit.
- X2 CLIMAX AGAINST: rel(j) ≥ 3 and the minute closes against the trade → get out.
- X3 DRY STALL: j ≥ 30 minutes after entry, the last 15 minutes' volume ÷ their clock expectation ≤ 0.6 × the day's relative volume
  at entry (RTH volume to the entry ÷ its clock expectation), open profit < 0.10 ATR14 → get out.
RANDOM-TIMING TWIN (200 draws per cell): the same number of trades closed early, at minutes-after-entry drawn from the rule's own
exits, on random trades that were still open then.

## Pass (9 legs × 3 rules = 27 looks, ≈ 1.4 beat a 95 % twin bar by chance — so all of the following)
Mean net per trade (% of ATR14) with the rule above the unchanged leg in BOTH 2010-19 and 2020-26 · not below it in 2025-26 · total
over all years above 95 % of the twins · the rule fires on ≥ 5 % of trades. Printed: max drawdown in ATR units, win rate, points.
A PASS is a candidate for the leg's forward record, not a rule. No other thresholds after this run.

## Results
### Run 2026-11-20 (out/volume_exits.txt)
(Two crashes in the program were fixed before any rule result had been printed: a tuple index and the twin's index type. Rules unchanged.)
**0 of 27 cells pass.** Every volume exit lowers the total on every leg except one cell (ORB best-of + dry stall +62.5 vs +56.8 ATR,
twin 97 %, but below the leg in 2020-26 and 2025-26 → FAIL).
X1 CLIMAX WITH → take profit: worse than random early exits on all nine legs (beats 0-19 % of twins; totals −15 … −51 %: cascade
119.7 → 86.2 ATR, gap or retest 89.2 → 55.3, 5m flag 36.9 → 18.0). Win rate rises 9-13 points and the money falls — a loud bar in the
trade's favour is followed by MORE in its favour; it is a reason to stay in.
X2 CLIMAX AGAINST → out: totals −6 … −62 %; lowers max drawdown on six legs (ORB 12.2 → 4.2 ATR, gap or retest 6.9 → 4.6) but no
better than random early exits (twin 0-50 %).
X3 DRY STALL → out: totals −1 … −26 % except the ORB cell; twin 11-97 %. Gap or retest: +3.92 / +6.64 / +2.68 vs +3.72 / +7.50 / +2.01,
twin 95 % — below the leg in 2020-26 → FAIL.
Closed: volume is not an exit signal on these legs. Holding to the plan's stop / target / time is better.
