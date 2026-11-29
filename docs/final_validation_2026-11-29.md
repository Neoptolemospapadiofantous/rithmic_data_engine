# Final overview and validation before the first trading day (written 2026-11-29, trading starts 2026-11-30)

The plan itself is in `docs/golive_plan_2026-12.md` ("Final plan and validation — 2026-11-29" and the adopted rules under it).
The re-run procedure is `docs/validation_process_2026-11-29.md`. This page is the last check: what was re-verified tonight,
how much of the plan is fitted, and what to keep in mind while trading it.

## The plan in one paragraph
Lucid Pro 50K evaluation, by hand from the dashboard /flags page: 1-minute flags on the gap side, 09:30–11:30 ET, at most 2 a day,
2 NQ fixed, skip a flag whose stop is over 30 points, no megacap-earnings or CPI mornings, and with every flag a PASS EXIT limit at
the price where the balance reaches $53,000. Funded: flags, cascade, weak-day long, gap retest at 1 MNQ each and the 10:00 momentum
trade at 2 MNQ (half off at +1 R, stop to entry, rest to 15:54); every payout taken as soon as it is allowed.

## Re-verified tonight (2026-11-29, 13:00–14:00 ET)
| Check | Result |
|---|---|
| Account rules: Lean proof + four implementations compared day by day (`research/lean/prop_rules/check.sh`) | PASS, 3 of 3 wrong variants caught |
| Stage switch (`scripts/stage_switch.sh selftest`) | PASS, 15 cases |
| Both stage configs (`nq_executor --check-config`) | OK; both `dry_run: true`, neither unit running |
| /flags pad logic (21 fixed-input checks: GO, SKIP · STOP TOO WIDE, PASS EXIT price, weak-day, gap retest) | all pass |
| Dashboard typecheck + lint, page load | clean, no console errors |
| Collector, Postgres, dashboard backend, timers (pre-open 09:00 ET, day plan) | running / scheduled |
| VIX file | current (2026-11-27 close 23.81) |
| Calendar 2026-11-30 | clear (NFP 12-04, FOMC 12-09, CPI 12-10, roll Z6 → H7 12-10) |
| Earlier today: four key tests re-run byte-identical; headline reproduced by `prop_pipeline.py`; flag list reproduces exactly | see the plan doc |

Not verifiable before the open: live ticks (the market reopens 18:00 ET), and every live state of the page (GO, the ticket, the chart lines).

## How much of this is fitted — rule by rule
| Rule | Where it came from | Overfit risk |
|---|---|---|
| Gap side, 1-minute flag shape (arm F) | fixed 2026-11-05/08, tested 2010–26, every later test used it unchanged | low for the shape; the size of the edge is uncertain (it failed a deflated-Sharpe bar on 2026-11-05) |
| Window 09:30–11:30 | the edge is 09:30–11:00; 11:30 kept | low |
| At most 2 a day, second flag kept | tested 2026-11-29: dropping it lowers the pass rate | low |
| Earnings + CPI skip | adopted 2026-11-05/08 | low (few days) |
| 2 NQ fixed | best of 4 sizes on 2026-11-29 | medium: chosen on the same replay it is quoted on |
| Skip a stop over 30 pts | passed on a small sample; follows from arithmetic (31 pts × $40 > the $1,200 daily limit) | low as a rule, but see "few trades" below |
| PASS EXIT | arithmetic, no fitted number; 41 → 54 % in the replay | low |
| Funded book of five | 83 % paid within 6 months is the best of 40+ variants on about 8–12 independent windows; the only pre-registered pass is 61 % | high for the number, medium for the choice |
| Gap retest and 10:00 at 2 MNQ in the funded book | founder decisions, not tested passes | stated as such |

Nothing tested tonight or in the last three days found a better configuration: VIX, dealer gamma, six gap-retest filters, 5-minute flags,
1 NQ, trails, the box break, the second-flag rule, dropping an overlapping leg — all failed. These are the best configurations we have;
they are not proven. The evaluation costs about $50 a try, which is why trading it is reasonable before the forward test is complete.

## Things to keep in mind
1. **Most flags are skipped right now.** Stops have widened with the market: 30 % of 2026's flags have a stop over 30 points
   (2 % in 2024, 12 % in 2025). In the forward dry record since 2026-11-10 (`lucidflex_abk_flags_dry`, 13 sessions, 10 flags)
   **8 of 10 had a stop over 30 points and would have been skipped.** The 2 kept flags were both winners (+246 and +696 points);
   that is luck on a sample of two, not evidence. Expect whole days and weeks with SKIP on the pad. Do not lower the bar by hand.
2. **Few flags win.** 12–17 % close positive after costs; the result is the rare large winner. A run of 6–10 losers is ordinary.
3. **One losing flag is most of a day.** A 30-point stop at 2 NQ is $1,200 + costs, the daily limit.
4. **The forward test is not finished.** The plan of 2026-11-10 was a forward test to 12-09 and live from 12-14. Starting on
   11-30 is earlier than that plan; the dry flags book has 13 of 20 sessions and 10 trades.
5. **The pass rate is a replay figure** on few independent windows: 54 % (2021–25 starts), 53 % (2025–26). Budget for 2–3 evaluations.
6. **Contract:** Z6 until the roll to H7 on 2026-12-10 (the calendar label that said "→ Z6" was wrong and is fixed in the SQL file;
   applying it to the database needs the founder's approval).
7. **The bot can trade the evaluation rule since tonight, but has never sent an order to Lucid.** Built 2026-11-29 evening: the
   wide-stop skip (`wf_max_stop_pts` 30) and the pass exit (`wf_pass_usd` 3000) in the engine, 7 new unit tests, the full gate run
   (23 pass; the golden replay fails exactly as it has since 2026-11-24, before this change). Lucid's help centre permits bots and
   trade copiers (read 2026-11-19). Still open before it trades live: the order route on the Lucid login (one order test, needs the
   founder's yes), a dry session on that login, and the founder's switch of `dry_run`. The funded book of five is not built in the bot.
8. **Disk:** the main disk is 96 % full (39 GB free).

## Before the open
1. Buy the evaluation; log in to Quantower with the Lucid Rithmic login.
2. /flags → settings → preset "Lucid Pro 50K · evaluation · pass big (2 NQ flags)" → save. Without it the pad does not use the
   fixed 2 NQ, and the wide-stop skip and the PASS EXIT price are not shown.
3. Chart on 1-minute.
4. Optional, for the dry bot alongside: add the `RITHMIC_LUCID_*` lines to `.env` (the founder, not in chat), then
   `scripts/stage_switch.sh set-login --prefix RITHMIC_LUCID --account <id>`; the configs stay dry.
