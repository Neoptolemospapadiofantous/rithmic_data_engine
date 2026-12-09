# Finishing the last $320 on a flag: plain stop, break-even, or a trail on the way to the pass price — pre-registered 2026-12-09 06:30 ET, before any run

Founder 2026-12-09: "now I want to get this 320 usd. how can I go about it. the best scenario is trail the flag to 16 points that I need".
Same account state, flags, day filter, sizes and fills as research/preregistered/2026-12-08_flag_finish_size.md (needs $320, room $2,580,
day stop $1,200, ≤ 2 flags a day, 60 sessions, live-filtered flags since 2020, target = the pass price recomputed at each entry).
What changes is how the stop is managed between the entry and that target, walked minute by minute (inside a minute the stop is checked
first, from the stop level set by the minutes before; the entry minute never counts for the target):
  P     the flag's own stop, untouched (what the bot does)
  BE    once price has gone half-way to the target, the stop moves to the entry price
  TRT   the stop trails behind the best price by the target's distance (so it reaches the entry price as the target is touched)
  TRH   the stop trails behind the best price by half the flag's risk
  HALF  the stop starts at half the flag's risk and is not moved
Sizes 2 NQ and 1 NQ; slippage 1 and 2 ticks (a stop exit pays one more).
PASS for an alternative, at a size, only if its pass rate is ≥ 3 points above P at that size overall AND in both 2020-22 and 2023-26
starts AND not below P at 2 ticks. Four alternatives × two sizes. Printed: passed, failed, median sessions, first flag hits its target,
and the best cell of all against 2 NQ plain.
Program research/programs/flag_finish_trail.py → out/flag_finish_trail.txt.
