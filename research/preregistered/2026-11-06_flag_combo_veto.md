# 2026-11-06 — Add positive flags, veto only the clearly bad ones (written before the run)

Founder: "has to be a better filtering, combination. that we can utilize". Lesson of today's grades / matrix / A+ / size tests: dropping
POSITIVE trades loses on the account; a filter must drop trades that LOSE. So: widen with flags that earn (the gap side on every chart),
then veto only cells with a clearly negative history, plus the earnings skip (2026-11-05_flag_earnings_gaps.md, −0.25 vs +0.35 R).
Pool and machinery = 2026-11-06_flag_daily2.md (every chart its own instance, $130 risk, green stop per chart; cells, shrunk prior R,
expanding window from 2015). Gap side only. At most two a day, in entry order. Read-only; research/programs/flag_combo_veto.py.
VETO = skip a flag whose cell's shrunk prior R per trade is < −0.10 (sum R ÷ (n + 20) over earlier years; a thin cell is ≈ 0, never vetoed).
EARN = skip a session in research/programs/inputs_earnings/earnings_sessions_engine_rule.txt (a mega-cap release since the prior close).
C0 gap side, every chart, 09:45-15:00, ≤ 2 a day (= flag_daily2 D3, the control).
C1 C0 entries 09:45-11:00 only + VETO.
C2 C0 + VETO.
C3 C0 + VETO + EARN.
Trade level, 2019-22 / 2023-26: R per session, trades a day, AND the dropped trades' R per trade and total (a filter passes this part
only if its dropped trades total ≤ 0 in BOTH eras).
Account (Lucid Flex 50K as before), $130 risk, alone and M · M · C · F, vs the current best (arm D every flag $130). Adopted as a paper
candidate only if the dropped-trades clause holds AND, at 50 % edge, P(never paid) is ≥ 3 points lower than the current best in BOTH
periods, P(paid ≤ 6 months) not lower, and the zero-edge rows do not show the same gain.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_combo_veto.py → out/flag_combo_veto.txt). **FAIL — the dropped-trades clause fails for every
filter.** Trades a "clearly negative" cell vetoed went on to earn: C1 +1.20 / +0.62 R per trade (2019-22 / 2023-26), C2 +0.34 / +0.55,
C3 (+ earnings skip) +0.34 / +0.42. A cell's bad history does not predict its future. R per session: C0 +0.264 / +0.210, C1 +0.145 /
+0.116, C2 +0.170 / +0.156, C3 +0.184 / +0.139 (current best +0.169 / +0.137). Account (50 % edge, never paid 2019-24 / 2025-26, in
M · M · C · F): C0 9 / 27, C1 8 / 27, C2 9 / 27, C3 8 / 27 % vs current 6 / 27 %.
