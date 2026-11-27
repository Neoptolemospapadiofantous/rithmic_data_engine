# 2026-11-06 — Options-expiry week on ES: replication of battery 9's N2 near-miss (written before the run)

Battery 9 N2 (skip the week holding the month's third Friday) missed its bar on NQ: kept − dropped +0.63 R, p 0.011 vs 0.0083. One
replication on a market it was not chosen on: ES gap-side wick flags, research/programs/out/flag_pullback/es_break.csv (the same
strategy code on the ES cache), net R at today's ES cost the way flag_pullback_score.py scores ES. Read-only; research/programs/opex_week_es.py.
PASS: on ES, non-OPEX-week trades − OPEX-week trades > 0 in BOTH 2010-18 and 2019-26, and within-year permutation p ≤ 0.05 (one-sided)
over 2010-26. Descriptive: NQ split into quarterly vs monthly OPEX weeks (quarterly Fridays have no RTH bars in the cache, so a quarterly
OPEX week here is Mon-Thu).
A pass → a paper variant (skip OPEX week) on NQ, judged forward; never a live change from this alone.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/opex_week_es.py → out/opex_week_es.txt). **FAIL.** ES not-OPEX − OPEX week: −0.26 R (2010-18),
+0.43 R (2019-26), pooled +0.10, p 0.33 — the sign flips between periods. NQ by kind: quarterly OPEX weeks +0.31 (2010-18) → −0.28 (2019-26,
n 46), monthly +0.05 → −0.02; the NQ near-miss is mostly 46 quarterly-week trades since 2019. Not adopted, no paper variant.
