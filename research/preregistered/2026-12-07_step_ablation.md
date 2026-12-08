# The live flag rule with one step removed at a time — pre-registered 2026-12-07, before any run

Founder 2026-12-07: "what are all the set of steps we have" → "what else can we test" → "go for it" (items 1, 2 and 4 of the
list given: remove each step one at a time; the day filter on data it was not chosen on; live fills against the test's
assumptions). This file is item 1, with item 3 of the same list (a skipped flag uses one of the day's two) as one more variant.
Item 2 is `2026-12-07_day_filter_oos.md`; item 4 is a measurement, not a test.

Why: every test so far ADDED a condition to the flag rule. Nobody has asked which of the conditions the bot already carries
do any work. A step whose removal changes nothing is a number we tune for no reason.

Program `research/programs/step_ablation.py` → `out/step_ablation.txt`. Shared code of `eval_from_962.py` unchanged (1-minute
paths, in-trade walk, cost 1.16 pt + 0.25 pt on a stop, pass exit, day flatten −$1,100, 20 MNQ = $40 a point). Every attempt
starts from the live account's state, which has not changed since 2026-12-06: balance −$220.00, level −$1,182.20, room $962.20.
Starts MAIN 2021-11-26 → 2025-10-31, RECENT 2025-11-03 → 2026-09-30.

Lists: `build-exp/wick_flag_replay_gate` on `config/abk_flags_config.json` with the keys below changed, over
`edge_lab_live/cache`, 2021-10-01 → the last session in the cache. One list per variant, written to `out/step_ablation/`.

BASE = the live rule tonight: the list config with `wf_to` 90 (entries 09:30–11:00) and the four skip files of the live bot
(mega-cap earnings, CPI, Fed days, expiry week); flags only on small-gap days (|09:30 open − prior 16:00 close| ÷ the 14-session
range below its own 250-session median, the definition of `eval_from_962.py`); at most 2 flags a day; a flag with a stop over
40 points is skipped and uses one of the two.

## Checks first — any failure → VERDICT: INVALID, nothing judged
1. The refreshed live list from a fresh start with the 30-point rule gives 52 % / 48 % within 1.5 points (the standing check).
2. The same list with the 2026-12-06 filter (small gap and not expiry week, as day sets) gives 43 % / 34 % within 2 points.
3. This program's own evaluation loop gives exactly the result of `eval_from_962.py`'s loop on the same list and options.
4. Every variant list passes the list's own parity check (path found, same exit ≥ 95 %, mean difference ≤ 0.5 pt).

## Judged (18) — each is BASE with ONE step removed or loosened
Day selection
- D1 no mega-cap earnings skip · D2 no CPI skip · D3 no Fed-day skip · D4 no expiry-week skip · D5 no gap-size filter
- D6 no gap-side rule (`wf_gap` false: flags on either side)
Window
- W1 entries to 11:30 (`wf_to` 120, the setting before 2026-12-06) · W2 entries all day (`wf_to` 385)
Flag shape
- F1 pole of any size (`wf_pole_x` 3 → 1) · F2 no share-of-bars-with-the-move rule (`wf_pole_up` 0.6 → 0)
- F3 any pullback depth (`wf_pull_lo` 0.05 → 0, `wf_pull_hi` 0.7 → 1) · F4 no flag-range rule (`wf_flag_range` 1 → 100)
- F5 no wick-size rule (`wf_wick` 0.3 → 0) · F6 no close-position rule (`wf_pos` 0.5 → 0)
Trade and count
- T1 no stop limit (a stop over 40 points is taken) · T2 a flag skipped for its stop does NOT use one of the day's two
- T3 no target (`wf_tgt_k` 2 → 100: stop, pass exit, day flatten or 15:55) · T4 up to 5 flags a day
(T2 and T4 use a list made with `max_daily_trades` 5; its first two flags a day must equal BASE's on ≥ 99 % of days, printed.
In T2 the engine was in the skipped trade while it ran, so a flag that formed during it is missing: T2 is a lower bound.)

Not testable by a setting, so not here: the side of the 09:30 open and of VWAP (no key switches it off; the straight-path rule
is already off, `wf_straight` 0); the −$1,100 day stop and the 15:55 flat (the firm's rules); the pass exit.

Already closed and NOT re-run: target 0.75× / 1× / 1.25× / 1.5× / 3× the pole and the entry buffer (2026-11-30 to-do round);
stop limits 21 / 23 / 30 / 50 points and "fits the room" (2026-12-01, 2026-12-06); no second flag after a loss (2026-12-06).

## Decision rule, fixed before the run
Result of a variant = share of starts that pass within 40 sessions; every start is in the denominator.
- REMOVE (candidate): the variant is ≥ BASE + 5 points on MAIN and on RECENT, and ≥ BASE in at least 4 of the 5 start years.
- CARRIES WEIGHT: the variant is ≤ BASE − 5 points on MAIN and on RECENT.
- NO CLEAR EFFECT: anything else. The step stays as it is; this file does not recommend removing it.
Printed for every variant: pass rate, median sessions, dead within 40, flags taken a year, net R per taken flag by period.
18 variants are judged at once: one REMOVE by luck is likely, so a REMOVE is a candidate for the founder's decision and a
forward watch, never a config change from this file.

VERDICT: PASS n of 18 (n steps marked REMOVE) / FAIL 0 of 18 — no step should be removed. Nothing here changes the bot.
