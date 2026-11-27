# Gap retest: skip fresh crosses through the 09:30 open (2026-11-10, founder: "sure")

Origin: found 2026-11-09 in quant_tier_openside.py AFTER looking at 12 cells (4 legs × 5/15/30 min). Gap retest trades where price was on the
WRONG side of the 09:30 open 5 min before entry lost in 2010-14 / 2015-19 / 2020-26 (−8 / −41 / −160 $/trade, n 52 / 93 / 165).
Every year 2010-2026 was visible when the rule was found, so the 2025-26 holdout is SEEN, not sealed. Only forward trades are clean evidence.

Specs (research/programs/specs_20261109_openside/), all = gap_or_retest__full + one clause, entry at the 5m bar close cl(5,1):
- `gor_base`         — unchanged gap_or_retest (reference, same binary, same day)
- `gor_side5`        — keep only if sign(gap)·(op(5,1) − open) ≥ 0   (price on the gap side 5 min before entry)
- `gor_side5_not`    — the complement (the trades the filter removes)
- `gor_side10`       — same with op(5,2) (10 min before) — neighbour setting
Run: build-exp/edge_lab run … --trades, full history, cost as edge_lab's default.
PASS (all): gor_side5 passes edge_lab's gates (walk-forward + controls); its walk-forward net/trade > gor_base's in 2010-19 AND 2020-26;
gor_side5_not has walk-forward net ≤ 0; gor_side10 points the same way (neighbour holds). Holdout 2025-26 reported, marked SEEN.
A PASS earns a paper id `gap_or_retest__side5` next to `gap_or_retest`; any live use stays the founder's call after ≥ 40 forward trades.

## Result (run 2026-11-09 17:10 ET, build-exp/edge_lab, data to 2026-11-05; reports in research/programs/specs_20261109_openside/out/reports/)
Walk-forward pts/trade at 0.25 pt cost (edge_lab's own verdicts use 1.0 pt):
| spec | n | all | 2010-19 | 2020-24 | 2025-26 (SEEN) | edge_lab |
|---|---|---|---|---|---|---|
| gor_base | 1356 | 9.42 | 2.10 | 19.20 | 6.19 | PASS |
| gor_side5 | 1352 | 9.90 | 2.62 | 20.06 | 8.84 | PASS (controls 100 %, robustness 7/7) |
| gor_side5_not | 147 | −7.31 | −3.05 | −6.13 | −43.2 (9) | FAIL at screen |
| gor_side10 | 1180 | 10.06 | 2.77 | 18.93 | 9.17 | PASS |
PASS by the letter on all four gates. Size: +0.48 pts/trade (~5 %), side5 beats base in 9 of 15 years (2020 −415 pts, 2021 −234).
Why the trade count barely moves: with max_trades 1 a skipped fresh-cross retest is replaced by the same day's next qualifying retest.
Verdict: a small, consistent refinement, not a new edge. Paper id `gap_or_retest__side5` needs a new TrendStrategy knob (not built).
