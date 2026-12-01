# Evaluation: the to-do round of 2026-11-30 (items 1, 2, 4, 5, 6, 7, 8, 9 of research/backlog_2026-11-30.md)

Founder 2026-11-30: "what else can we test" → "add todo and test" (run in market hours on the founder's word; bot flat and halted).

Program research/programs/eval_todo_round.py → out/eval_todo_round.txt (+ out/eval_todo_round/: replay configs and lists). Shared
code of eval_abc.py (bars, paths, the evaluation, the judge, the random selection, the engine replay `build-exp/wick_flag_replay_gate`).
Live rule: NY 1-minute flags, gap side, 09:30–11:30, ≤ 2 a day (a skipped flag uses a slot), 20 MNQ, skip a stop over 30 pts, target
2 × the pole capped by the pass price (+1.5 pts), day flatten −$1,100, $2,000 end-of-day trailing room (locks at +$100), target
+$3,000. Starts MAIN 2021-11-26 → 2025-10-31, RECENT 2025-11-03 → 2026-09-30. LIVE must reproduce 52 % / 48 % within 1.5 points.

## Parts

1. BOTH day filters: small gap (gap ÷ ATR below its 250-session median) AND not the monthly expiry week. Controls printed: each alone
   (this morning 62 / 61 and 59 / 55). Judged with the random selection of the same number of flag days. Caution: both filters were
   picked from this same data this morning, so their combination is selected twice; a pass is a forward watch only. (1 judged)
2. Account shape — a MAP, not judged: target $3,000, room $1,500 / $1,750 / $2,000 (live) / $2,500 / $3,000, day flatten 55 % of the
   room, size 10 / 20 / 30 MNQ. (A 100K account with twice the target, room and size is the same cell.)
4. Entry buffer: the stop-entry order sits N ticks farther than live (N = 2, 4, 6, 8). The flag's stop and target PRICES stay, so the
   risk grows by the buffer. An order not filled within 2 bars, or after price reached the stop level first, is cancelled and uses no
   slot (as the engine: valid 2 chart bars, cancelled when the wick's extreme gives way). Uses the replay with no daily cap for the
   later flags of a day; approximation: later flags are taken as the replay found them. (4 judged)
5. Target = k × the pole, by engine replay (`wf_tgt_k`): k = 0.75, 1.0, 1.25, 1.5, 3.0 (live 2.0). (5 judged)
6. Side after 10:00: (a) after 10:00 only flags that agree with BOTH the gap and the move from the 09:30 open to the 10:00 bar's
   close (a filter, random selection); (b) before 10:00 the gap side, from 10:00 the 10:00 side even against the gap (replay with
   `wf_gap false`, first two qualifying flags). (2 judged)
7. Jobs-report (NFP) days: flags only from 10:00 / from 10:30 (filters, random selection). (2 judged)
8. Day-limit overshoot — a MEASUREMENT: a day ended by the flatten closes $40 / $65 / $100 past −$1,100 (day 1 live: $65).
9. Start filters — reported like A12 / A13 this morning (pass rate of the starts in the subset, percentile of 1,000 random start
   sets; neighbouring starts share flags, so the percentile is generous): start on a small-gap day, outside expiry week, on a
   high-ATR-third day. Not judged.

## Decision rule, fixed before the run (14 judged)

RECOMMENDED only if ALL hold: pass rate ≥ LIVE + 5 points on MAIN and on RECENT; median sessions to pass ≤ LIVE + 5; pass rate ≥ LIVE
in at least 4 of the 5 start years 2022–2026; filters (parts 1, 6a, 7): MAIN at or above the 95th percentile of 100 random selections.
A replay list that fails the parity check is INVALID and not judged. With 14 judged, about one lucky pass is expected.

VERDICT: PASS n of 14 / FAIL 0 of 14.
