# Evaluation with a trailing stop (2026-11-30)

Founder 2026-11-30, after the second live flag went +56.8 pts (+$2,270 open) and closed at the day limit (−$441.90): "so trail for the
eval stage doesnt work" → "today with trail we could have gotten at least 1500 no? even then we would have failed? validate this".
Today's trade on the recorded ticks (scratch, before this file): trail 0.5 R → +$1,507, trail 1 R → +$1,137, break-even after +1 R → −$53,
trail armed at +2 R → no change (−$393).

Program research/programs/eval_trail.py → out/eval_trail.txt. Same account, costs, starts and method as 2026-11-30_eval_entry.md (LIVE must
reproduce 52 % / 48 % within 1 point). The stop is moved only after a completed 1-minute bar and never loosens; R = the flag's stop
distance; the target stays (the flag's own or the pass price). Honest fill: a bar that opens through the stop fills at its open.

- TR-A trail 0.5 R behind the best high (low for shorts), from the entry
- TR-B trail 1 R behind the best
- TR-C after a 1-minute close at +1 R: trail 0.5 R behind the best
- TR-D after a 1-minute close at +2 R: trail 1 R behind the best
- TR-E after a 1-minute close at +1 R: stop to the entry

Decision rule, fixed before the run: RECOMMENDED only if pass rate ≥ LIVE + 5 points on MAIN and on RECENT, median sessions ≤ LIVE + 5,
pass rate ≥ LIVE in at least 4 of the 5 start years 2022–2026. Also reported per variant: net points and winners per flag. One day
(today) picked these rules, so today's result is not evidence for them.
