# The evaluation with flag entries in the first 30 minutes only — pre-registered 2026-12-08 10:00 ET, before any run

Founder 2026-12-08: "what about trades for the first 30m only" → "add the first 30m test tonight".
Known (docs/research_2026-11-26.md §2, descriptive, one window at a time): the flag rule earns +0.38 R a trade for entries 09:30–10:00
(+0.28 / +0.51 in 2010–19 / 2020–26), +0.33 R for 10:00–10:30, +0.38 R for 10:30–11:00 (0.00 since 2020). Not known: whether a
narrower entry window passes the Lucid Pro 50K evaluation more often — fewer flags usually means more days to the target.

Method = research/programs/straight_size_eval.py unchanged (its account model, its live day filter, its starts): flag list
`edge_lab_live/flags_abkcfg_trades.csv`, 2 NQ a flag, stop limit 40 points, small-gap days outside expiry week and Fed days,
target $3,000, room $2,000 trailing to a lock at +$100, day stop $1,200, an evaluation started on every session 2020-01 → 2026-06,
120 sessions to finish. Cost 0.25 + 1 tick (and 2 ticks as the stress view).
The list holds the day's first two flags, so cutting it by entry minute is the same as running the bot with that window.

Variants (entry minute ≤ the time):
- LIVE  09:30–11:00 (the bot today) — the base.
- W30   09:30–10:00.
- W60   09:30–10:30.

A variant PASSES only if ALL hold:
- pass rate ≥ LIVE + 5 points over all starts AND in each era (2020–22, 2023–26), at 1 tick;
- not below LIVE at 2 ticks;
- median sessions to pass ≤ 1.5 × LIVE's;
- pass rate ≥ the 95th percentile of 200 random cuts that keep the same number of LIVE flags per year (is it the early window, or
  just trading less?).
Printed, not judged: flags kept, evaluations per pass, share unfinished after 120 sessions.

VERDICT: PASS n of 2 / FAIL. Program research/programs/flag_first30_eval.py → out/flag_first30_eval.txt. Read-only; the bot is not changed.
