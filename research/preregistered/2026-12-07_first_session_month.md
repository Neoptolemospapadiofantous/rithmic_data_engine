# Flags on the first session of the month — pre-registered 2026-12-07, before any run

Founder 2026-12-07: "what are some other tests" → "test all now" (item 8 of the list given). Run in market hours on the
founder's word (the bot is flat and stood aside today; files on the second drive only, lowest priority).

Idea, from how institutions schedule: new money (pension contributions, monthly fund inflows) is put to work on the first
session of the month. If that makes the morning trend cleaner — or messier — the flags should show it.

Already closed and NOT re-run: month-end and quarter-end rebalancing and the other calendar flows on the flags
(2026-11-05 round 3, all fail); the month-end rebalancing trade itself (2026-11-02 web ideas 2). The FIRST session was not in them.

Program `research/programs/first_session_month.py` → `out/first_session_month.txt`. Standalone, no account simulation.
List: `build-exp/wick_flag_replay_gate` on `config/abk_flags_config.json` with `wf_to` 90 and the live bot's four skip files,
NQ, 2010-07-01 → the last session. Net R per flag = (points − 0.25 − 0.25 − 0.25 more on a stop exit) ÷ |entry − stop|.
FIRST = the first NY session of a calendar month in the bar cache. Periods 2010-18, 2019-24, 2025-26.

## Judged (2)
- BETTER: net R per flag on FIRST sessions is above the 95th percentile of 1,000 random sets of the same number of flag days
  (seed 20261207) AND above the other days' in all three periods.
- WORSE (a skip-day candidate): below the 5th percentile of the same random sets AND below the other days' in all three periods.
Printed, not judged: the last session of the month, the first three sessions, the count of flag days in each.

VERDICT: PASS n of 2 / FAIL 0 of 2 — the first session of the month is an ordinary flag day. Nothing here changes the bot.
