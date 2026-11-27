# 2026-11-06 — Bigger grading matrix for the gap-side flags (written before the run)

Founder: "increase the matrix" (after the per-chart A-E grades failed, 2026-11-06_flag_chart_grades.md). Same base, cost, expanding
window (each graded year uses only earlier years; first graded year 2015) and evaluation. Read-only; research/programs/flag_matrix.py.
M1 CELL MATRIX — cells = chart group (1m / 2m / 3-5m) × side (long / short) × entry time (09:45-10:14 / 10:15-10:44 / 10:45-11:00) ×
   ATR regime (ATR ÷ its prior-250-session median, terciles cut on 2010-14) × gap size (|09:30 open − prior close| ÷ ATR, terciles cut on
   2010-14) = 162 cells. A cell is traded in year Y if its shrunk R per trade over the years before Y is > 0, shrinkage
   (sum R) ÷ (n + 20) toward 0 (an empty / thin cell is traded only if its little history is positive).
M2 20 FEATURES — the 12 flag features + 8 context features known at the entry: gap ÷ ATR (signed with the trade), ATR regime, relative
   volume 09:30 → entry vs the prior 20 sessions, move since the open ÷ ATR (signed), range so far ÷ ATR, prior session range ÷ ATR,
   weekday, prior VIX close. Ridge per chart group as in the grades test (λ = 10 × features), A-E quintiles, discard D-E.
M3 20 FEATURES + ALL PAIRWISE PRODUCTS (210 terms), ridge λ = 10 × terms, same.
PASS (each; 3 tests → p ≤ 0.0167): per session vs taking every flag > 0 in BOTH 2019-22 and 2023-26, paired session bootstrap
p ≤ 0.0167 on 2019-26. Descriptive: trades kept, R per trade by grade / by traded vs skipped cells per era.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_matrix.py → out/flag_matrix.txt; 1,369 trades with every feature). **All three FAIL** —
per session vs every flag, 2019-22 / 2023-26:
- M1 162-cell matrix: −0.056 / −0.011, p 0.89. Kept cells +0.58 / +0.50 R per trade vs skipped +0.30 / +0.07 — better per trade, but the
  skipped trades still earn, so the day total falls.
- M2 ridge, 20 features: −0.022 / −0.039, p 0.85; grades not ordered (2023-26 A −0.01 · B +0.68 · C +0.66 · D −0.02 · E +0.43).
- M3 ridge, 20 features + pairs: −0.047 / −0.090, p 0.99; 2023-26 kept +0.20 vs skipped +0.56 (reversed).
Seen after the run, NOT tested: M1 keeps ~55 % of trades at a higher R per trade in both eras. Whether fewer, better trades help a
prop ACCOUNT (fewer losing days vs less profit) would be its own registered account test.
