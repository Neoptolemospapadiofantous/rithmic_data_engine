# Evaluation pass rate: every flag in the window instead of at most 2 a day (2026-11-30)

Founder 2026-11-30, after day 1 of the evaluation (two flags stopped, the market then went to the target): "test instead of 2 trades
a day as many as possible within the time".

The live evaluation (Tradeify Growth 50K): NY 1-minute flags, gap side, ≤ 2 a day, 20 MNQ ($40/pt), skip a flag whose stop is over
30 pts, exit at the pass price (+1.5 pts), day flatten −$1,100, $2,000 end-of-day trailing room (locks at +$100), target +$3,000.

Program research/programs/eval_many_flags.py → out/eval_many_flags.txt (+ out/eval_many_flags/: the replay config and list). It runs
the shared code of eval_abc.py (bars, paths, the evaluation, the judge) unchanged. One replay of the engine
(`build-exp/wick_flag_replay_gate`, config abk_flags, `max_daily_trades 99`, no day limit inside the replay) gives every flag of the
rule, one position at a time. The day flatten −$1,100 stays in every variant (it is applied inside the trade, as live). Cost per flag
0.91 pt commission + 1 tick entry, + 1 tick on a stop. Starts: MAIN 2021-11-26 → 2025-10-31, RECENT 2025-11-03 → 2026-09-30.

Checks before anything is judged: LIVE must reproduce 52 % / 48 % within 1.5 points; the new list must pass the parity check (≥ 95 %
same exit reason, ≤ 0.5 pt mean difference); the new list with only the first two flags a day taken is printed next to LIVE.

Already known (eval_abc A5, same day, not re-judged): three flags a day 53 % / 46 % (LIVE 52 / 48). The 6-a-day replay of that run
never had a day with 6 flags (most 5), so this test is close to it by construction.

## Variants — a grid (founder, minutes later and before any run: "or a grid test")

- Grid 1: flags a day {1, 2, 3, 4, no cap} × size {5, 10, 15, 20, 30 MNQ}, day flatten −$1,100 — 25 cells (live = 2 a day, 20 MNQ).
- Grid 2: flags a day {1, 2, 3, 4, no cap} × day flatten {−$800, −$1,100, −$1,400, −$1,900}, 20 MNQ — 20 cells.
- One more cell: no cap, 20 MNQ, −$1,100, no more flags that day after a winning flag.

46 cells are judged (5 of grid 2 repeat grid 1; some repeat eval_abc A5–A7 and A10's neighbours). With 46 cells, 1–2 lucky ones are
expected; a starred cell counts for more when its neighbours in the grid are also above LIVE.

Reported, not judged: flags a day in the list; net points per flag by its order in the day (1st, 2nd, 3rd, 4th and later), both
periods; the three-a-day control.

## Decision rule, fixed before the run

A variant is RECOMMENDED only if ALL hold:
1. pass rate ≥ LIVE + 5 points on MAIN and on RECENT;
2. median sessions to pass ≤ LIVE + 5;
3. pass rate ≥ LIVE in at least 4 of the 5 start years 2022–2026.

VERDICT: PASS n of 46 / FAIL 0 of 46. A RECOMMENDED variant is a candidate for a forward check, not a config change; nothing here
changes the live bot.
