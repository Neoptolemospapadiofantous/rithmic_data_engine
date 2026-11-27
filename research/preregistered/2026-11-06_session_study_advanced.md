# 2026-11-06 — Advanced session tests (written before the run)

Founder: "do more advanced tests for the sessions" (after 2026-11-06_session_study.md: no strategy depends on London; one session does not
predict the next; three effects that held 2010-22 reversed in 2023-26). Read-only; research/programs/session_advanced.py. NQ 1-minute
bars (data/edge_lab/cache/NQ.csv, ET wall clock, 2010-07 → 2026-10-16), the day's ATR14 (nq_atr_edge_lab.csv), CBOE VIX closes
(data/regime/VIX_History.csv, the PRIOR close only). Eras 2010-18 / 2019-22 / 2023-26.

## Nothing here changes a book. A result is "STABLE" only if it holds with the same sign in all three eras at the stated bar; STABLE
results become candidates for their own pre-registered strategy test, nothing more.

S1 TIME-OF-DAY MAP. 44 half-hour slots 18:00 → 16:00. Per slot and era: mean return ÷ ATR (bps of ATR), t-stat (days as units),
share of the day's absolute movement. Benjamini-Hochberg FDR q = 0.05 across the 44 slots within each era. STABLE = significant after
FDR in all three eras with the same sign.

S2 SESSION STATES. Each session = UP (efficiency ≥ 0.55, close > open), DOWN (≥ 0.55, close < open), CHOP. 3×3 transition matrix for
ASIA→LONDON, LONDON→NY OPEN, NY OPEN→MIDDAY, MIDDAY→CLOSE, and CLOSE→next ASIA. Chi-square independence per era; effect size =
mutual information in bits vs 1,000 within-era shuffles of the second session (p_MI). STABLE = p_MI ≤ 0.01 (Bonferroni over 5 pairs)
in all three eras; the cells that drive it are reported.

S3 OVERNIGHT LEVELS. ON = ASIA + LONDON (18:00-09:29). Per NY session (09:30-15:59): P(trades above the ON high), P(below the ON low),
P(both), which first; by gap side (open above / inside / below the ON range) and by |gap| ÷ ATR tercile (cut on 2010-18). Baseline: the
same probabilities for a random-walk path with the day's own NY range placed at a random start inside the ON range (1,000 draws/day) —
reported as observed − baseline. Descriptive (no decision).

S4 REGIMES. NY OPEN range ÷ ATR, efficiency, trend share by prior-VIX bucket (< 15, 15-20, 20-30, ≥ 30) and by weekday. Kruskal-Wallis
per era. STABLE = p ≤ 0.01 in all three eras and the same ordering of the extreme buckets.

S5 WHEN DID IT CHANGE. For the effects that reversed in 2023-26 — CASCADE and FLAGS with "London trended in the trade's direction"
(2026-11-06_session_study.md) and FLAGS on a wide 09:30-09:44 range (2026-11-05_flag_day_drivers.md T3) — the rolling 250-trade
difference (condition − rest, R per trade) and a CUSUM change-point (the split maximising the before/after difference, with a
1,000-shuffle p). Reported: the change date and whether it coincides across the three effects. Also the rolling 250-day NY OPEN
efficiency / trend share, to see whether the session itself changed.

## Results
(appended after the run)
Run 2026-11-06 as written (research/programs/session_advanced.py → out/session_advanced.txt). **Nothing is STABLE.**
- S1: no half-hour slot is FDR-significant with the same sign in all three eras (2010-18 had 01:30 / 02:00 / 07:00 up; none repeat).
- S2: no session state (UP / DOWN / CHOP) predicts the next session's in all eras (ASIA→LONDON only in 2010-18, LONDON→NY OPEN only in
  2019-22, then gone).
- S3: design slip — the overnight range runs to 09:29, so the NY open is always inside it; only that group exists. The NY session takes
  the overnight high 64-66 % and the low 55-61 % of the time, 1-3 points LESS than a random placement of its own range: overnight levels
  behave like random levels (slightly repelling), as the 2026-10 level studies found.
- S4: NY open range / efficiency do not depend on the prior VIX bucket or the weekday in a stable way (weekday p 0.18 / 0.03 / 0.004,
  with a different weekday standing out in each era).
- S5: the "reversals since 2023" are NOT statistically real either: change-point p 0.49 (CASCADE × London), 0.50 (FLAGS × London), 0.57
  (FLAGS × wide opening). The rolling differences swing ± around zero for London agreement — noise, not a regime change. The
  wide-opening difference is positive at every year end 2012-26 (+0.03 … +0.73; overlapping windows, so not independent) — the most
  persistent-looking condition in this study, still unproven (within-year permutation p 0.28, 2026-11-05 T3). NY OPEN itself has not
  changed: efficiency 0.45-0.51, trend share 38-46 %, range 0.63-0.69 × ATR every year since 2011 (2025-26 at the top: 0.50-0.51 / 45-46 %).
