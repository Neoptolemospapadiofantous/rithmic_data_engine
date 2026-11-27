# 2026-11-03 — mining the paper fleet's own 16-year engine replays for something more to trade (sequential out-of-sample)

Written BEFORE the data was aggregated. Founder: "we need to find something more to trade". Source (read-only export, written
2026-11-03T14:07Z): ~/starnet-work/rithmic_engine/research_data/daily_pnl_1full.csv — per strategy per session, net points per contract
after the paper broker's costs (commission 1.82 / MNQ, 3 ticks slippage, stops at the crossing print), from the real paper engine.
Labels: nq_bars_m1 (1m-bar replay 2010-07 → 2021-05), nq_bars (2021-01 → 2023-02), nq_hist (2024-03 → 2026-10), tradeify (forward
paper 2026-09-21 → today). Program `research/programs/fleet_history_mine.py`.

## Selection — each stage uses ONLY its own period; a strategy must pass every stage in order
S1 (choose, nq_bars_m1, 2010-07 → 2021-05): ≥ 200 trades; daily-P&L PF ≥ 1.25; t of daily P&L ≥ 3.5 (≈ Bonferroni for ~5,000
   strategies at a one-sided 5 %… a family-wise screen, not a guarantee); positive in 2010-15 AND 2016-21.
S2 (confirm 1, nq_bars from 2021-06 → 2023-02, the months not in S1): net > 0 and PF ≥ 1.10.
S3 (confirm 2, nq_hist 2024-03 → 2026-10): net > 0 and PF ≥ 1.10.
S4 (forward paper, tradeify since 2026-09-21): reported only (too short to judge).
Duplicates: strategies with identical daily P&L series are collapsed (trade_set_id); overlay variants of one base count as one family —
report the family. Only strategies that are live_runnable on the executor (leaderboard flag) are eligible for a trading recommendation;
others are reported as research.

## Read
A survivor of S1-S3 is a CANDIDATE for edge_lab + readiness (not straight to trading). If none survives, the fleet adds nothing to the plan.
Also printed: how many pass S1, and how many of those pass S2 and S3 (the decay curve).

## Results (appended after the run)
Run 2026-11-03 ~10:45 ET as written (out/fleet_history_mine.txt) + a coverage look (labels and best strategies per replay) added after.

**Nothing survives — 0 pass S1.** The 2010-21 replays cover few strategies: 354 at 1m (`nq_bars_m1`), 574 at 5m (`nq_bars_m5`, run on the
founder's "test 5m as well") — none has t ≥ 3 (best 1m t −1.7, best 5m t +0.45 PF 1.12). 2024-26 tick/MBO replay (`nq_hist`, 7,196
strategies with ≥ 100 days): 1 with t ≥ 3 (beta_on_1800__lv_room, t 3.1, PF 1.67, 254 days — 1 of 7,196 is chance; bar replay 2021-23 PF
0.94, forward PF 0.68).

**⚠ Finding that matters more: the 1-minute BAR replay (`nq_bars`, `nq_barcheck`) is biased for intrabar strategies.** In nq_bars
(2021-01 → 2023-02, 1m bars → 4 synthetic prints) 567 of 6,227 strategies show t ≥ 3, led by tight-target ORB variants at PF 2.5-2.7 / t 9.
The SAME strategies on the tick/MBO replay 2024-26 and on forward paper: orb_5_10_5__tp1 PF 2.68 → 0.42 (fwd 0.76), orb_3_10_5__tp15
2.59 → 0.44 (fwd 0.33), orb_1_15_10__tp1 2.54 → 0.47 (fwd 0.58). A different market regime cannot explain 2.6 → 0.4 across all of them;
the bar replay's synthetic print order lets small targets fill before stops. **No decision should rest on `nq_bars` / `nq_barcheck`
results for strategies with targets or stops inside a 1-minute bar's range** (the CLAUDE.md "history" note lists nq_bars as the NQ
2010-07 … 2023-02 history label — results under it need this caveat). The edge_lab research (1m OHLC with stop-first ordering inside a bar)
is the conservative counterpart and is unaffected.
