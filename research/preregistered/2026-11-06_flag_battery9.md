# 2026-11-06 — Gap-side wick flags: battery 9, six context filters not tested before (written before the run)

Founder: "make sure data are clean and lets do more research". Base = arm D's 1,452 trades (out/flag_battery2/base_feat.csv), net R at
today's cost; read-only, research/programs/flag_battery9.py. Not tested before (checked against every flag prereg 2026-10-19 → 11-06:
ES, VIX, overnight, levels, gap, yesterday's direction, pole volume, news, earnings already done).
N1 RELATIVE VOLUME — NQ volume 09:30 → the entry minute ÷ the mean of the same window over the prior 20 sessions; high = ≥ the 2010-18
   median.
N2 OPTIONS-EXPIRY WEEK — the Mon-Fri week holding the month's third Friday.
N3 TURN OF THE MONTH — the month's last trading day and its first three.
N4 5-DAY MOMENTUM AGREES — the entry price vs the close five sessions earlier, same sign as the trade (kept = agrees).
N5 MONDAY OR FRIDAY vs Tuesday-Thursday.
N6 YESTERDAY WAS BIG — the prior session's RTH range ≥ its ATR.
For N1, N2, N3, N5, N6 the KEPT side is the one with the higher R per trade on 2010-18 (chosen there, frozen).
PASS (each; 6 tests → p ≤ 0.0083): kept − dropped ≥ +0.15 R per trade in BOTH 2019-22 and 2023-26, same sign in 2010-18 (true by
construction for the chosen-side filters, so for those 2010-18 adds nothing), within-year label permutation on 2019-26 p ≤ 0.0083, and
the dropped trades' total R on 2019-26 ≤ 0. A pass → a paper variant, never a live change.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_battery9.py → out/flag_battery9.txt; 1,452 trades). **All six FAIL.**
| filter | kept side | kept − dropped 2019-22 / 2023-26 | p | dropped total 2019-26 |
|---|---|---|---|---|
| N1 relative volume | high | +0.20 / −0.16 | 0.45 | +146 R |
| N2 OPEX week | skip it | +0.62 / +0.66 | 0.011 (bar 0.0083) | −15 R |
| N3 turn of month | skip it | −0.62 / −0.18 | 0.88 | +95 R |
| N4 5-day momentum agrees | agree | +0.18 / +0.46 | 0.17 | +35 R |
| N5 Monday / Friday | skip them | −0.31 / +0.02 | 0.62 | +137 R |
| N6 yesterday big | skip | −0.20 / −0.12 | 0.72 | +143 R |
N2 follow-up on ES: research/preregistered/2026-11-06_opex_week_es.md — FAIL.
