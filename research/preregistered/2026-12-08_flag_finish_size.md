# Finishing the evaluation: which size for the last $320 — pre-registered 2026-12-08 10:25 ET, before any run

Founder 2026-12-08: "what about optimizing our exit strategy" → "on the flags".
Flag exits already closed (not re-run): trails (structure, ATR, 0.5 R), fixed 1R / 2R targets, partial exits, wider / tighter stops,
break-even, the six nightly exits at 1 NQ. The one exit that helped is live: the pass exit (target pulled in to the pass price).
New here: the account is $316.52 short of the target, so the pass exit will be a SMALL target and the size sets its shape.

State used (broker, after 2026-12-08): needs $320 including fees; max-loss level locked at start + $100 → room $2,580;
day stop $1,200; at most 2 flags a day; at most 60 sessions.
Flags: the live-filtered list exactly as research/programs/flag_first30_eval.py LIVE (risk ≤ 40 pts, small-gap days, not expiry
week, not Fed days, entries ≤ 11:00), since 2020-01-02. Prices from the 1-minute NQ cache.

## Rule per size (2 NQ, 1 NQ, 5 MNQ, 2 MNQ)
- Points needed N = remaining dollars ÷ ($ per point × contracts) + cost, recomputed before each flag (after a loss more is needed).
- From the flag's entry: WIN when a 1-minute bar's extreme reaches entry + N in the trade's direction before a bar touches the stop;
  the stop is checked first inside a bar, and the entry minute counts for the stop only (conservative). An optimistic read that also
  counts the entry minute for the target is printed, not judged. Neither by 15:55 → exit at that close.
- Cost: commission $5.76 (NQ) / $1.82 (MNQ) a contract round trip; 1 tick slippage on the entry and 1 more on a stop exit.
  Stress: 2 ticks each.
- Account walk from every session since 2020 as a start: PASS when the remaining dollars are reached, FAIL at the max-loss level,
  unfinished after 60 sessions.

## Verdict
The baseline is 2 NQ (what is live). Another size PASSES only if its pass rate is at least 3 points higher overall AND in both
2020-22 and 2023-26 at 1 tick, and not lower at 2 ticks. Otherwise: FAIL — keep 2 NQ.
Printed, not judged: per-flag hit rate of the first attempt, median sessions to pass, fail rate, the optimistic read.

VERDICT: PASS n of 3 / FAIL. Program research/programs/flag_finish_size.py → out/flag_finish_size.txt.
