# A regression score for the day, in place of the two yes / no day rules — pre-registered 2026-12-06, before any run

Founder 2026-12-06: "any models we can utilize? regressions?" → "test all 3" (range sizing and the range-scaled stop limit are
2026-12-06_range_sizing_flags.md V1-V4; this is the third: the day filter as a score).

Target: the day's total net R of its flags (stop ≤ 40 points, at most 2), cut at the 1st and 99th percentile of the training years.
Inputs, all known at 09:30: |gap| ÷ ATR14; gap up or down; expiry week; prior-session range ÷ ATR14; prior-session efficiency
(|close − open| ÷ range); prior-session close position on the gap's side; prior close against its 50-session mean, signed with the
gap; overnight range ÷ ATR14; log prior VIX close; the range forecast REL of range_sizing_flags.py; weekday.
Model: ridge regression (alpha 10, standardised inputs), refit at the start of every calendar year on all flag days before it;
first forecast year 2016. Rule: trade a day only when its score is above the median score of the training days.

Evaluation: the list-based Lucid Pro 50K model of day_filter_oos.py. Periods 2016-01 → 2018-12, 2019-01 → 2021-10,
2021-11 → 2026-09. RECOMMENDED only if in ALL THREE the pass rate is ≥ every-day + 5 points AND above the 95th percentile of 200
random day sets of the same size. Printed: the two-rule day filter on the same periods, net R per flag on taken against skipped
days, and the model's weights in the last fit.

VERDICT: PASS / FAIL. Program research/programs/day_score_model.py → out/day_score_model.txt. Nothing changes the bot.
