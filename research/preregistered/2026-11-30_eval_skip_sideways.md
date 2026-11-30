# Evaluation: skip flags after a sideways morning (2026-11-30)

Founder 2026-11-30: "well first 1-2 hours was going side ways" (both of the day's flags, 10:52 and 11:17, came after the session
had ranged 0.22-0.27 ATR without direction). eval_trail_chop.txt already showed choppy-morning flags still earn +5.6 pts a flag
under the live rule; this asks the account question directly: is the evaluation better without them?

Program research/programs/eval_skip_sideways.py → out/eval_skip_sideways.txt. Account, list, costs, starts and the LIVE check as
2026-11-30_eval_entry.md. A skipped flag uses no slot. Known at the entry:
- CH: (entry − 09:30 open) in the trade's direction ÷ (session high − low so far) < 0.5.
- SW: the session's range so far < 0.30 ATR (ATR = mean high−low of the prior 14 NY sessions).
Variants: skip CH flags · skip CH flags from 10:30 · skip SW flags from 10:30 · skip every flag from 10:30 (the time-only control)
· skip CH-and-SW flags from 10:30.

Decision rule, fixed before the run: RECOMMENDED only if pass rate ≥ LIVE + 5 points on MAIN and on RECENT, median sessions ≤ LIVE
+ 5, ≥ LIVE in 4 of the 5 start years 2022–2026, and MAIN at or above the 95th percentile of 100 random skips of the same number
of flags. Today suggested the idea and is not evidence for it.
