# 2026-11-06 — Every chart grades its own flags A-E, the bad grades discarded (written before the run)

Founder: "each chart has its own flag rates a b c d e etc. each chart should has its own. and discard the ones that we dont want."
Base = arm D's gap-side wick flags (out/flag_battery2/base_feat.csv, 1,452 trades, the 12 entry features TrendStrategy::wf_last_feat()
gives: minute, pole bars, flag bars, pole × bar, pullback, flag range, wick, close position, pole up-share, straightness, VWAP distance,
risk × bar). Net R at today's cost. Read-only; research/programs/flag_chart_grades.py.
Prior: one pooled model learned nothing (2026-11-04_flag_clusters.md: ridge took 1,972 of 1,979 flags). New here: one model PER CHART.
Chart groups: 1m, 2m, 3-5m (4m and 5m have 44 and 19 trades before 2019, too few alone).
Model: ridge regression of net R on the 12 standardized features, λ = 10 × n_features, fitted per group on EVERY year before the graded
year (expanding window; first graded year 2015). Grades = the score's quintiles on that training set: A top 20 % … E bottom 20 %. No
grade ever uses its own year or later.
G1 PER-CHART GRADES: discard D and E (take A-C), every chart its own model.
G2 CONTROL: the same with ONE pooled model for all charts.
PASS (G1): per session vs the base > 0 in BOTH 2019-22 and 2023-26, paired session bootstrap p ≤ 0.025 (2019-26), AND per session vs G2
> 0 in both eras (else one model would do). Descriptive: R per trade by grade A-E per chart group and era (should fall from A to E).
A pass → the grades on /flags as a paper column first, forward-tested, before any bot filters on them.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_chart_grades.py → out/flag_chart_grades.txt). **FAIL.** Taking grades A-C, per session vs the
base: +0.007 (2019-22), −0.069 (2023-26), p 0.82; keeps 378 of 696 trades. The pooled control is worse (−0.085 / −0.092); per-chart beats
pooled (+0.091 / +0.023, p 0.004) only because pooled is worse — neither beats taking every flag.
Grades do not fall from A to E out of sample: 1m 2019-22 A +1.91 · B +0.15 · C +1.14 · D −0.05 · E −0.02, but 2023-26 A +0.22 · B +0.59 ·
C +0.33 · D +0.37 · E +0.39; 2m and 3-5m cells (6-22 trades) jump around (3-5m 2023-26: A −1.04, E +1.27). No grade column on /flags.
