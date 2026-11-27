# 2026-11-03 — Nikkei-agree gate on the plan's gap legs, at account level (queue item 6)
Written BEFORE the run. 2026-11-01 (cross_market_eu_asia.py) found that the gap retest earns more when the Nikkei cash session (20:00 →
02:00 ET, HistData CFD, ±0.2 own-ATR) agrees with the trade (+0.17 vs +0.06 R). Its 2025-26 read was already SEEN, so nothing here is
an unseen test. The remaining question is account level: does skipping the gap legs' trades when the Nikkei session DISAGREES (≥ 0.2,
opposite sign) raise the Lucid Flex 50K plan's ≤ 3-month payout odds? Plan model as plan_tests_20261103.py. The gap retest is skipped
on disagree days; the 10:00 pair's GAP-side entry is skipped too (its momentum side still trades if it fires).
Also: agree-minus-disagree difference in R per leg, with a two-sample t, by period. Bar: ≥ +5 points of ≤ 3-month odds in both 2019-24
and 2025-26 and a leg difference with t ≥ 2 in 2011-24. Live use would need a daily Nikkei open/close by 09:25 ET (free sources exist).

## Results (appended) — out/nikkei_gate_plan.txt
**FAIL.** Leg differences, agree − disagree in 2011-24: gap retest +0.11 R (t 1.22), pdm_gap +0.18 R (t 1.07), the funded rr075 shape −0.01 R
(t −0.09). None reaches t 2. Disagree days were still positive before 2025 (+0.06 / +0.07 / +0.09 R). Plan level: ≤ 3-month odds 46 → 37 %
in 2019-24 (worse) and 51 → 68 % in 2025-26 (better). The 2025-26 gain sits in the period that was looked at when the gate was found
(2026-11-01), so it is not evidence. Not adopted. If it is ever revisited, it needs forward data only.
