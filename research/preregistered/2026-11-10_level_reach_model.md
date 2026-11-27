# Level-reach probability model (pre-registered 2026-11-10)

Founder: "I want to find a model that would tell me probabilistically where price should go — which level".
Program: research/programs/level_reach_model.py → out/level_reach_model.txt. Written BEFORE the run; never edited after
(addenda only, dated, below a line).

Different from earlier work (level probability map, level_to_level, level_next_candle, bias_target): those asked bounce vs
break / direction and found ≈ 50 %. This asks for a CALIBRATED PROBABILITY of reaching each level, and of which side is
reached first, and whether anything beats a pure-volatility (distance-only) baseline.

## Data
1-minute NQ and ES bars, data/edge_lab/cache (bar start, New-York wall clock), RTH 09:30-15:59, 2010-07 → 2026-11
(research/programs/bias_features.load: days with ≥ 300 RTH bars). ATR = prior 14 RTH sessions' true range (shifted).
VIX = CBOE close of the last date before the session (data/regime/VIX_History.csv).

## Decision points
Every 15 min from 09:45 to 15:30 ET (24 per day). Information = bars that closed before the decision minute; price P = the
previous bar's close. Buckets reported separately: founder AM (09:45-11:15), midday (11:30-14:45), founder PM (15:00-15:30).

## Levels (known at the decision)
PDH, PDL, PDC (prior RTH), ONH, ONL (18:00 → 09:29), OPEN (09:30 open), ORH, ORL (09:30-09:44), HOD, LOD so far, VWAP and
VWAP ± 1 / ± 2 SD (volume-weighted SD of the typical price, RTH so far), round numbers (NQ every 100, ES every 25; the
3 nearest above and below). Duplicates at the same price keep one row (priority order as listed). For each decision take the
nearest 3 levels above and 3 below P with |distance| > 0.05 ATR.

## Targets
(a) touch: the level lies inside [low, high] of some bar in the window starting at the decision minute — within 30 min,
    within 60 min, and by 15:55 (windows end at 15:55 at the latest).
(b) first-reach: of the nearest level above and the nearest below, which is touched first by 15:55; "neither" reported as a
    share and excluded; both in the same first bar = ambiguous, excluded.

## Baselines
- B0, driftless Brownian motion: per-minute variance profile v(t) in ATR² units = 2010-19 NQ mean of the Parkinson variance
  (h − l)² / (4 ln 2) / ATR² by minute of the session. Touch probability for a level at distance d over the window
  = 2 (1 − Φ(|d| / √Σv)). First-reach P(above first) = b / (a + b) (a, b = distances to the two levels).
- B1, empirical lookup: touch rate on 2010-19 NQ by |d| bucket (0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.75, 1, 1.5, 2, 3, ∞)
  × B0-window-variance decile, per horizon; first-reach by decile of b / (a + b).

## Model M
Logistic regression (standardised, C = 1) and HistGradientBoosting (200 iterations, learning rate 0.05, 31 leaves,
min 200 per leaf, L2 1.0) — fixed, never tuned on test. One model per horizon + one first-reach model. Features (decision
time only): signed and absolute distance in ATR, B0 z = |d| / √Σv, minutes left in the window, level type (one-hot), side
(above / below), move since open in ATR, gap in ATR, gap side × level side, VWAP distance in ATR, range so far / ATR,
prior touches of the level today (bars before the decision with low ≤ L ≤ high, log1p, capped 30), VIX prior close, day of
week, plus side × (move since open, gap, VWAP distance) for the logistic. Train NQ 2010-19 only.

## PASS (all must hold, per target; the better of LR / HGB named before reading test = HGB, LR reported alongside)
1. M beats B1 and B0 on log-loss AND Brier in NQ 2020-26, NQ 2025-26 and ES 2010-26 (ES with the NQ-fitted model and
   NQ-fitted baselines).
2. Margin: log-loss improvement over the better baseline ≥ 1 % with a day-block bootstrap (1,000 resamples) 95 % CI > 0,
   in each of the three test sets.
3. Calibration: expected calibration error (15 equal-width bins) ≤ 0.02 in each test set.
Also reported: first-reach AUC for M vs B0 and B1, permutation importance (HGB, 2020-26, log-loss increase) by feature
group, and the founder-hours map: touch probability by distance 0.1 / 0.25 / 0.5 / 1.0 / 1.5 ATR × 30 / 60 min / close,
B0 vs empirical (2020-26), for real levels and for virtual levels at the same distance (is a level a magnet?).

## Controls (look-ahead traps)
- Shuffled labels (60-min target): M must fall to ≈ base rate, worse than B1.
- Stale features (60-min target, every feature taken 15 min earlier): must lose only a little vs the real features; a large
  gap means a leak. A deliberately leaked feature (move over the next 15 min) must show a large gain — proves the
  pipeline can see a leak.
A PASS is a candidate for display on /flags (out/level_reach_model.json), not a trading signal.
