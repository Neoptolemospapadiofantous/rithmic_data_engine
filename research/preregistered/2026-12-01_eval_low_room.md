# The evaluation from where the account stands: stop limit, size and trails with $834.70 of room (pre-registered 2026-12-01, before any run)

Founder 2026-12-01, after the 09:54 ET flag was skipped by the 30-point stop limit and ran ~100 points: "WE NEED TO GET THE EXACT limit of
what we need", "so trail on these flags with 2 NQ would not work" → "retest". Backlog item 16 (a).

Every earlier test started the account fresh ($2,000 of room, $3,000 to make). The live account is at $48,834.70: $834.70 of room,
$4,165.30 to make. This test starts EVERY attempt in that state (balance −$1,165.30 against the start, floor −$2,000, end-of-day
trailing, lock at +$100) and asks which rule passes most often from there.

Program research/programs/eval_low_room.py → out/eval_low_room.txt. Shared code of eval_state_rules.py (bars, 1-minute paths, the flag
list `flags_abkcfg_trades.csv`, the in-trade walk) unchanged; its own evaluation loop adds a start balance, a stop limit, a size and a
"bank" exit. Starts MAIN 2021-11-26 → 2025-10-31, RECENT 2025-11-03 → 2026-09-30. Check first: from a fresh start the live rule must
reproduce 52 % / 48 % within 1.5 points, else INVALID.

BASE = the rule as it stood this morning, from the low-room state: ≤ 2 flags a day, 20 MNQ, skip a stop over 30 pts, pass exit, day
flatten −$1,100 (which is past the room: a flatten ends the account).

## Judged (17), each against BASE
- A, stop limit at 20 MNQ: 40 pts (live since 09:57 ET), 50 pts, none.
- B, 10 MNQ: limit 30, 40, none.
- C, size to the room (the largest size ≤ 20 MNQ at which the flag's full stop, with cost and slip, leaves at least $50 of room; no
  such size → the flag is skipped and uses a slot): limit 30, 40, none.
- D, in-trade rules at 20 MNQ, limit 40: trail 1 R behind the peak from the entry; trail 0.5 R from the entry; stalled 5 min after
  +1 R → trail 0.5 R; gave back half after +1 R → exit; at 50 % of the pass → lock half the peak; at 50 % of the pass → stop to entry.
- E, bank while the room is under $1,000 (20 MNQ, limit 40): exit the whole trade at +30 pts; at +50 pts.

## Decision rule, fixed before the run
RECOMMENDED only if ALL hold: pass rate ≥ BASE + 5 points on MAIN and on RECENT; pass rate ≥ BASE in at least 4 of the 5 start years
2022-2026. (No sessions condition: from this state a slower pass is acceptable.) Printed for every variant: pass rate, median sessions
to pass, and the share of attempts that end on their first losing day.

VERDICT: PASS n of 17 / FAIL 0 of 17. A RECOMMENDED variant is a candidate for the founder's decision; nothing here changes the bot.

**Amendment 1 (2026-12-01, after the first run, the statistic only):** the first run printed "size to the room" at 100 % / 100 % for all
three limits. That is an artefact, not a result: the pass rate was taken over FINISHED attempts, and an account sized to its room can
never be closed (each loss is smaller than the room left), so every finished attempt is a pass and the attempts that drift for months are
left out. Fixed for every variant and for BASE: an attempt counts as a pass only when it passes within 40 sessions, and every start is in
the denominator; printed beside it: dead within 40 sessions, still open after 40. The rules, the variants, the data and the bar (+5 points
on both periods, 4 of 5 years) are unchanged. First output kept as out/eval_low_room_run1_invalid.txt.
