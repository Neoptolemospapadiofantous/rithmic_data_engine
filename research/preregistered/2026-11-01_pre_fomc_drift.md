# 2026-11-01 — Pre-FOMC announcement drift on NQ (Lucca & Moench 2015; Kurov, Wolfe & Gilbert 2020 "disappearing") — online round 2, item D

Written BEFORE the run. Published claim: most of the equity premium 1994-2011 accrued in the 24 h before the 14:00 ET FOMC statement
(E-mini S&P); later work says it faded after ~2016 (press-conference meetings). Never tested on this repo's data. FOMC dates:
data/edge_lab/cache/fomc.txt (calendar table, 137 dates 2010-26). Program research/programs/pre_fomc_drift.py, read-only on the NQ cache.
Windows (ET), every FOMC decision day D with a prior trading day D−1:
 W1 the paper's: long at 14:00 on D−1 → 14:00 on D (overnight hold — personal account only, illegal on Tradeify/Lucid)
 W2 legal part: long 09:30 → 13:55 on D (flat before the statement)
 W3 day-before afternoon: long 14:00 → 15:55 on D−1
 W4 the statement itself: long 14:05 → 15:55 on D (not a drift claim — context only)
Each window: mean NQ points, in ATR units, t, by era 2010-15 / 2016-19 / 2020-24 / 2025-26, against the SAME window on all non-FOMC days.
Cost 1 pt scaled by ATR/441. **PASS** = W1 or W2 mean > 0 in every era, t ≥ 2.0 over 2010-24, and ≥ 0.10 ATR better than the non-FOMC
same-window mean in 2010-24 AND in 2020-26 (8 meetings a year → ~120 observations; anything weaker is noise). Else FAIL.

## Results (out/pre_fomc_drift.txt)
ALL FOUR FAIL by the rule. W1 (the paper's 24-h overnight window): +0.158 ATR/meeting 2010-24, t 2.66, +0.10 ATR above other days — but
driven by 2020-24 (+0.264, +0.22 above other days) and ≈ 0 in 2025-26 (−0.009 on 10 meetings); 2010-15 ≈ other days (+0.016). The legal
intraday part W2 (09:30 → 13:55 on the decision day) is NEGATIVE (−0.060, 2016-19 −0.148 t −2.6) — the drift, where it exists, is in the
overnight hours, exactly as Lucca-Moench said. W3 and W4 ≈ 0. Reading: a 2020-24 artefact of the easy-money meetings on a sample of 40;
not tradable in a prop account (overnight) and not there in 2025-26.
