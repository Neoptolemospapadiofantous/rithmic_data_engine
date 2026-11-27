# 2026-11-06 — Gap-side wick flags: battery 10, trade the rule only while it is working (written before the run)

Founder: "more". An equity-curve gate was tested on other legs (2026-11-02_six_ideas.md idea 5), never on the flags. Base = arm D's
replay (out/flag_pullback/nq_break.csv), net R at today's cost; the gate reads only CLOSED earlier trades of the same replay (shadow
trades keep counting while the gate is off); a gated day is skipped whole. Read-only; research/programs/flag_battery10.py.
Q1 LAST 20 FLAGS — trade a day only if the sum of the last 20 flags' R before it is > 0.
Q2 LAST 60 SESSIONS — trade only if the sum of R over the prior 60 sessions is > 0.
Q3 LOSING STREAK — skip the day after 3 consecutive losing flag-days (net R < 0 on each).
PASS (each; 3 tests → p ≤ 0.0167): per session vs base > 0 in BOTH 2019-22 and 2023-26, paired session bootstrap p ≤ 0.0167.
Descriptive: share of days gated, worst 60-session drawdown in R with and without.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_battery10.py → out/flag_battery10.txt; 970 flag-days). **All three FAIL — every gate loses.**
- Q1 last 20 flags > 0: gates 280 flag-days, −0.071 / −0.013 / −0.026 R per session, p 0.81, worst drawdown 2019-26 38.2 R vs 32.8.
- Q2 last 60 sessions > 0: gates 287, −0.056 / −0.051 / −0.019, p 0.95, drawdown 32.6.
- Q3 skip after 3 losing days: gates 342, −0.050 / −0.091 / −0.116, p 1.00, drawdown 26.0.
Seen after the run, NOT tested: the days after a 3-losing-day streak are better than average (Q3 throws away the best days). Sizing UP
after a streak would be a new test that has to be registered before it is run, and a replication market for it is needed — ES's flags
lose overall, so ES cannot serve.
