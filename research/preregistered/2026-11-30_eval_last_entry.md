# Evaluation: ending flag entries earlier than 11:30 (2026-11-30)

Founder 2026-11-30, after a table of the flag result by 15-minute entry time (11:15–11:30: −0.54 R a flag since 2020, positive in 1
of 7 years; −0.26 R in 2010–19): "test ending entries at 11:15".

Program research/programs/eval_last_entry.py → out/eval_last_entry.txt. It runs the shared code of eval_abc.py (bars, paths, the
evaluation, the judge, the random selection) unchanged, on the live list `flags_abkcfg_trades.csv`. Live rule: NY 1-minute flags,
gap side, entries 09:30–11:30, ≤ 2 a day, 20 MNQ, skip a stop over 30 pts, pass exit +1.5 pts, day flatten −$1,100, $2,000
end-of-day trailing room, target +$3,000. Starts MAIN 2021-11-26 → 2025-10-31, RECENT 2025-11-03 → 2026-09-30. LIVE must reproduce
52 % / 48 % within 1.5 points, else INVALID.

## Judged (4)

Flags entered at or after the cut-off are not taken (they are the last flags of a day, so the earlier ones are unchanged):
last entry before 11:15 (the founder's ask), and its neighbours 11:00, 10:45, 10:30.

Reported: the share of flags each cut-off removes, both periods.

## Decision rule, fixed before the run

RECOMMENDED only if ALL hold: pass rate ≥ LIVE + 5 points on MAIN and on RECENT; median sessions to pass ≤ LIVE + 5; pass rate ≥ LIVE
in at least 4 of the 5 start years 2022–2026; MAIN pass rate at or above the 95th percentile of 100 random selections of the same
number of flags (run only when the first condition holds).

Caution written before the run: the 11:15 cut-off was suggested by a table read from this same list, so a pass here is partly
selection; the random selection and the two periods are the guard, and a pass is a forward watch, not a config change.

VERDICT: PASS n of 4 / FAIL 0 of 4.
