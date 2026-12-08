# The flag day filter on another market (ES) — pre-registered 2026-12-07, before any run

Founder 2026-12-07: "what else can we test" → "go for it" (item 2 of the list given; item 1 is `2026-12-07_step_ablation.md`).

Already closed and NOT re-run: the filter on NQ's earlier years (`2026-12-06_day_filter_oos.md`, NOT CONFIRMED on the pass
rate: +18 points in 2011-16 but under the random day sets' 95th percentile, +1 point in 2017-21; R per flag was better on filter
days in both periods). Correction to what the founder was told today: the NQ half of "data it was not chosen on" was done
yesterday. The one question left is another market.

The live day filter (flags only when the opening gap is small AND the session is outside expiry week) has only ever been looked
at on NQ. If it describes something real about mornings, the same flag rule on ES should show it too.

Program `research/programs/day_filter_es.py` → `out/day_filter_es.txt`. Standalone (no account simulation).

Lists: `build-exp/wick_flag_replay_gate` on `config/abk_flags_config.json` with `wf_to` 90 and the skip files earnings, CPI and
Fed days (NOT expiry week — that is half of what is measured), 2010-07-01 → the last session, on `edge_lab_live/cache`:
- ES: the same rule on ES bars (a folder whose NQ.csv is a link to the cache's ES.csv). The config's point value is not used —
  everything here is in points and R.
- NQ: for the two reference blocks only.

Day definitions, the live ones (`eval_from_962.py`), each market on its OWN bars: gap = 09:30 open − prior 16:00 close;
gap ÷ the mean high–low of the 14 sessions before; SMALL = below its own 250-session median known before the open;
EXPIRY WEEK = Monday to the third Friday. FILTER = SMALL and not EXPIRY WEEK.

Result per flag = net R: (points − cost − slip − one more slip when the exit was the stop) ÷ |entry − stop|.
ES 0.10 / 0.25 / 0.25 points ($5 a contract; one ES tick of slip); NQ 0.25 / 0.25 / 0.25 (as `flag_node_density.py`).
No stop limit. Gross R is printed next to it.

## Arms (2)
- A: ES, sessions 2011-09-01 → 2021-11-25 — another market, other years.
- B: ES, sessions 2021-11-26 → the last session — another market, the filter's own years.
Printed, not judged: NQ in the same two periods, in R; the two halves of the filter alone on every block.

## Decision rule, fixed before the run
The filter is CONFIRMED on an arm only if ALL hold:
1. net R per flag on FILTER days is above net R per flag on all flag days;
2. it is above the 95th percentile of 1,000 random sets of the same number of flag days from that arm (seed 20261207);
3. in each half of the arm (split at the middle flag day), net R per flag on FILTER days is above the other days'.

Limits, stated before the run: the filter was chosen for the evaluation's PASS RATE from a low-room start, not for R per flag,
and a filter can raise a pass rate by cutting bad streaks without raising mean R. The flag rule itself has never been judged
on ES 1-minute bars; if ES flags have no edge at all, the filter has little to act on. A FAIL here is "not confirmed on
another market", not "proved useless".

VERDICT: PASS n of 2 (arms where the filter is CONFIRMED) / FAIL 0 of 2. Nothing here changes the bot; the founder decides.
