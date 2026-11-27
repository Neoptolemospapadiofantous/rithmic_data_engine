# 2026-11-04 — ORB with a model that predicts the break

Founder (2026-11-04): "test orb with a model that predicts the break". Written BEFORE any run. Read-only research:
NQ + ES 1m cache (`data/edge_lab/cache/{NQ,ES}.csv`, ET wall-clock epochs, 2010-07 → 2026-10-16), VIX
(`data/regime/VIX_History.csv`). Program `research/programs/orb_break_model.py` → `research/programs/out/orb_break_model.txt`.
Python (numpy / sklearn), run under `flock /tmp/mm_research_heavy.lock nice -n 10`, never in RTH.

## What is already closed (do not re-derive; this test must beat these, not repeat them)
- Plain ORB 5/15/30/60 in every pasted shape: no edge (h100 lane 1: orb15 1R −2.08 WF, orb30 1R FAIL SCREEN; `orb5`/`orb15`
  FAIL CONTROLS).
- ORB on the GAP SIDE passes (`orbx15_gap` +6.84 WF, `orbx5_gap`); it is the opening-move family (with the 10:00 pair,
  gap retest, cascade). If the model only re-learns "trade the gap side", the verdict says so.
- ORB15 trend-or-reverse by regime (2026-10-18_orb_regime): fade negative everywhere, trend separates on gap / 1-min
  straightness but fails controls. Feature study + `edge_lab meta --page` take/skip: helped only the gap retest.
- H16 pre-open lean ORB: passed edge_lab in-sample, failed the 2025+ holdout.

## The trade (common to every rule)
RTH day, opening range m ∈ {5, 15, 30} minutes from 09:30 (high/low of the first m 1-minute bars). Decision time T = 09:30 + m.
A break = the first 1-minute CLOSE beyond the range in bars starting T … 11:59, filled at the next bar's open. Stop = the other
side of the range (distance floored at 0.05 × ATR14), target +1R, else flat at the 15:55 price (close of the 15:54 bar, or the
day's last bar on early closes). One trade a day. Stop and target in the same bar = stop (conservative). This is exactly the h100
lane-1 "plain ORB" shape.

## Targets
(a) **Which side breaks first** — y = 1 if the first close beyond the range is above it, 0 if below (days with a break by 11:59).
(b) **Follow-through vs fake-out** — given the first break, y = 1 if the trade nets > 0 R (target before stop, or a positive
15:55 exit).

## Features (known at the decision time only)
Model A (at T, before any break): gap = (09:30 open − prior RTH close) ÷ ATR14 (NaN on roll-window days, roll Thursday −3 … +6,
as edge_lab); overnight range ÷ ATR and the 09:29 close's position in it; prior day IBS, range ÷ ATR, body ÷ range (day type);
prior VIX close and its 1-day log change; range width ÷ ATR; range return (close at T − open) ÷ ATR; close position in the range;
1-min straightness = (close_T − open) ÷ Σ|1-min close changes| over the range; range volume ÷ the same window's 20-day mean;
aggressor delta (2·buy − total) ÷ total over the range — **2023-03+ only, NaN before** (labelled); ES range return ÷ ES ATR and
NQ−ES (each ÷ own ATR); the pre-open lean (open − 09:25 price) ÷ ATR; day of week.
Model B (at the break bar's close): all of model A's features, the side-oriented versions (gap, range return, ES return,
straightness, pre-open lean, overnight position − 0.5, delta, each × side), minutes from T to the break, the break bar's range ÷
ATR, overshoot = (break close − boundary) ÷ range width, the break bar's delta × side (2023-03+), break-close vs VWAP × side ÷ ATR.

## Models
- **GBM** = depth-2 boosted trees as `edge_lab meta` (meta.hpp: 150 rounds, shrink 0.05, min leaf 60, 10 bins) via sklearn
  `HistGradientBoostingClassifier(max_depth=2, max_iter=150, learning_rate=0.05, min_samples_leaf=60, max_bins=10)`
  (classifier: binary targets; NaN handled natively).
- **LOGIT** baseline = median-impute + standardise + L2 logistic (C = 1).
- **Rule baseline** = the gap side (`sign(gap)`, |gap| ≥ 0.1 ATR) — the known family, reported next to every model.

Walk-forward: for each test year Y = 2013 … 2024, train on every day before Jan 1 of Y (from 2010-07). In-sample OOS = 2013-24.
The holdout 2025-01 → 2026-10-16 uses models trained on 2010-07 → 2024-12 and is looked at ONCE, only for a cell that passes.

## Rules (fixed now; 5 rules × 3 ranges × 2 models = 30 cells)
- **R1 agree**: take the first break only if it is on model A's predicted side (p_up ≥ 0.5 → up).
- **R2 predicted side**: take model A's predicted side's first break, even if the other side broke first.
- **R3 confident agree**: R1 and model A's confidence |p − 0.5| ≥ the median confidence on that fold's TRAINING predictions.
- **R4 follow-through**: take the first break only if model B's p(win) ≥ the median p(win) on that fold's training predictions.
- **R5** = R1 and R4.

## Costs
Readiness v2: every trade scored as if taken today — gross points × (today's ATR14 ÷ the day's ATR14) minus today's cost per MNQ
round trip = 0.91 commission (1.82 $) + 0.45 spread/impact + k × today's ATR (k = 0.010 if the entry fill is on the 10:00
minute, else 0.002) + 0.5 pt if the trade exits at its stop. "Today's ATR" = the last ATR14 in the cache. Also reported: raw
points at edge_lab's 1.0 pt. If `research/cost_1000_recheck_2026-11-04.md` exists when the report is written, its measured cost
is reported too.

## Controls (per cell, on the in-sample OOS 2013-24)
- **C0 plain ORB**: every first break of the same m, no model (all days, OOS years).
- **C1 random direction**: the cell's own trades (same entry bar, same stop distance R, 1R target, 15:55), side by coin flip;
  2,000 seeds.
- **C2 shuffled-label model**: the same rule with model(s) refit on labels shuffled within each training fold; 20 seeds.
- **C3 random skip at the same rate**: from the C0 trades, the same number of trades per year drawn at random; 2,000 draws.
- Gap-side ORB of the same m (rule baseline) and the overlap of the cell's trades with it — for "is this new?", not a gate.

## PASS (all, in-sample 2013-24, metric = today-cost points per trade unless noted)
1. n ≥ 150, mean > 0, PF ≥ 1.15 and expectancy ≥ +0.08 R (ATR-scaled, as readiness R2).
2. Mean per trade > C0's mean (per trade only: a filter trades fewer days, so totals are reported, not gated).
3. C1 ≥ 99 %, C3 ≥ 99 %, C2: beats ≥ 19 of 20 shuffled-label seeds (99 % instead of 95 % because 30 cells are tested).
4. ≥ 60 % of the 12 years positive; both 2013-18 and 2019-24 positive.
5. t-stat (ATR-scaled net) ≥ 3.0 (readiness R9).
6. Positive at 2× today's modelled cost (R5).
AUC / accuracy is reported per target but is NOT a pass by itself.
Then the ONE holdout look for each passing cell: PASS if ≥ 30 trades, mean > 0 and mean > C0 on the holdout.
A passing cell whose trades overlap the gap-side ORB by ≥ 70 % (or whose top feature by permutation importance is the gap) is
reported as **the known opening-move family, not a new edge**. Nothing goes live; a PASS goes to edge_lab + readiness next.

## Amendment (2026-11-04, after the first in-sample run, BEFORE any holdout look)
ATR14 aligned to the edge_lab / readiness convention (`src/research/bars.hpp`: mean of the prior 14 RTH high−low ranges). The
first run used a true-range ATR (gaps included; "today's ATR" 398.5 vs readiness's 307.4), which mis-sizes today's cost and the
ATR features. First-run result, kept in `research/programs/out/orb_break_model_trueatr.txt`: **0 of 30 cells pass** (best
m15 LOGIT R3 +6.14 pts/trade, t 1.47). Nothing else changed; the re-run is the reported result.
