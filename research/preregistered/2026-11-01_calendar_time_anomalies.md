# 2026-11-01 — Published calendar / time-of-day anomalies on NQ (founder: "search online to find more strategies that could work and test them")
Written before the run. From the literature read today: turn-of-the-month (Lakonishok & Smidt; "the only persistent calendar effect in
S&P futures"), FOMC-day drift (Lucca & Moench), lunch 11:30–13:00 and 13:30–14:00 returns as new intraday factors (MDPI 2024), the
last-half-hour momentum (JFE 2021; tested yesterday, FAIL), pre-holiday effect, NFP day. Specs (NQ, cost 1 pt, confirm ES, 2010-24 gates,
holdout 2025-26 once; no stop unless stated = hold to the flat time):
| id | rule |
|---|---|
| cal_tom3 | long 09:30 → 15:55 on the first 3 trading days of the month (tdom ≤ 3) |
| cal_lastday | long 09:30 → 15:55 on the last trading day of the month (tdleft == 1) |
| cal_fomc_am | FOMC day: long 09:30 → 13:55 (the pre-announcement drift) |
| cal_fomc_pm | FOMC day: at 14:30 go WITH the 14:00–14:30 reaction, flat 15:55 (sign(px − at(14,0))) |
| cal_lunch_mom | at 13:00 go with the 11:30 → 13:00 move (≥ 0.15 ATR), flat 15:55 |
| cal_lunch_rev | at 13:00 go AGAINST the 11:30 → 13:00 move (≥ 0.15 ATR), flat 15:55 |
| cal_1330_mom | at 14:00 go with the 13:30 → 14:00 move (≥ 0.1 ATR), flat 15:55 |
| cal_friday | long 09:30 → 15:55 on Fridays |
| cal_prehol | long 09:30 → 15:55 on the day before a holiday |
| cal_nfp | NFP day: at 09:30 go with the 08:30 → 09:30 move (≥ 0.2 ATR), flat 15:55 |
PASS = edge_lab PASS and holdout net > 0. 10 tests → luck bar t ≈ 2.1. Prior results to reconcile: turn of month weak (+0.09 … +0.3 R,
2026-10-13 scratch), pre-FOMC drift no edge (N16), news fades fail, Monday long passes.

## Results — ALL 10 FAIL (2010-24). Turn-of-month +0.6 pts (fails walk-forward; 2025-26 +44.6 on 45 trades — one good stretch, not a rule),
last trading day +10.8 PF 1.42 (fails controls — the market's own drift on those days), FOMC morning +9.0 on 39 (too few, fails screen),
FOMC-reaction follow −2.8, lunch momentum +1.1 (controls), lunch reversal +1.4, 13:30 → 14:00 momentum −2.7, Friday −1.4, pre-holiday −0.2,
NFP −6.2. Agrees with the literature read today (Paz 2026: SPY intraday momentum out-of-sample Sharpe 0.39; arXiv 2605.04004: OHLCV-based
MNQ intraday signals do not survive a proper test).
