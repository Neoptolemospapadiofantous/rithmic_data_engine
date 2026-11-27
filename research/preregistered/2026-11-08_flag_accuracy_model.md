# Can a model make the 1m gap-side flag "super accurate"? (2026-11-08)

Founder: "there must be something we can try that makes it super accurate" → "from a testing perspective" → "for the flags".

Trades: arm D 1m (wf_tfs "1", 09:45-11:00), wick_flag_replay with EXIT_TGT=r1 (target = 1R) and FEAT=1, 2010-07 → 2026-11-06.
Label: win = the 1R target was hit (reason "target"). Baseline win rate ≈ 51-53 %; break-even at $5/NQ ≈ 51-52 %.
Features (all known at entry): the 13 engine features, entry minute, stop/ATR, gap/ATR, move since 09:30/ATR, 60-min move/ATR,
range so far/ATR, OR15 and overnight range vs their trailing 60-session medians, pole and session relative volume vs the same clock
minutes over 20 days, prior VIX close and 1-day change, trade number of the day, weekday, side.

Model 1 (probability model): gradient boosting (sklearn HistGradientBoostingClassifier, shallow, fixed settings) and logistic
regression. Model 2 (shape match): the last 30 one-minute closes before entry, as returns over ATR, mirrored for shorts;
p = share of winners among the 50 nearest TRAINING flags (Euclidean).
Evaluation: (a) strict split — train 2010-07 → 2019-12, test 2020-01 → 2026-11; (b) walk-forward — each year 2016-2026 trained on
all earlier years. Take only flags with p ≥ 0.60 and p ≥ 0.65.
Null: the same pipeline with labels shuffled within year, 50 times → the distribution of the high-confidence subset's win rate.
PASS ("super accurate"): test win rate ≥ 62 % on ≥ 80 test trades at p ≥ threshold, above the 95th percentile of the shuffled
null, in BOTH the strict split and the walk-forward. Also reported: AUC, $ on 1 NQ at the 1R target, and the effect of the same
filter on the normal pole-target trades.
