# Flags with a 2 R / 2.5 R target: slower per trade, faster to a payout? — pre-registered 2026-12-08 11:40 ET, before any run

Founder 2026-12-08: "these flags if we take them 2-2.5 R its not as good as letting it run. however. since we are taking profits
daily. it is faster to get payouts" → "test that".
Known (not re-run): a fixed target lowers the average flag. NOT tested: the same exits through the Lucid Pro 50K ACCOUNT, where the
funded stage pays only when the best day is ≤ 40 % of the cycle's profit — a rule that punishes one very large day.

Data: the refreshed trade lists (research/programs/prop_pipeline.py lists(live=True)); flags re-walked on the 1-minute NQ cache by
the walk of flag_profit_lock.py (entry minute = stop only; gap through the stop fills at the open; stop before target).
Account: prop_pipeline.run_pipeline, Lucid Pro 50K, evaluation = flags at 2 NQ, funded book = flags + 10:00 hold + cascade + weak day
at 1 MNQ each (the 2026-11-27 plan), 12 months from every start since 2021-11-26, one account at a time, fees counted.

## Variants of the FLAG exit (the other legs unchanged)
- BASE: the rule as it is (stop, the flag's own target, flat 15:55), re-walked.
- T20: target at entry + 2.0 R.   - T25: target at entry + 2.5 R.
Each is run two ways: F = the target in the FUNDED stage only (evaluation BASE), B = in both stages. 4 reads.

## A read PASSES only if ALL hold
- share of starts with first cash within 6 months at least 5 points above BASE, at 1 tick of slippage;
- 12-month net per start not below BASE at 1 tick;
- both also true at 2 ticks;
- the 6-month share is above BASE in both halves of the starts (to 2023-12-31, from 2024-01-01).
Printed, not judged: mean points and win rate per flag, median months to first cash, payouts and evaluations per year, never paid.

VERDICT: PASS n of 4 / FAIL. Program research/programs/flag_target_payout.py → out/flag_target_payout.txt.

## Addendum 2026-12-08 12:50 ET — AFTER the four reads above were seen (so: descriptive, not a registered read)
Founder: "its 2 NQ for the eval stage and then we trade normally our strategies". The case not run above: the target in the
EVALUATION only (2 NQ), the funded book unchanged. Same account model, same starts; also the first evaluation on its own
(pass rate, sessions to pass). Program flag_target_payout_evalonly.py → out/flag_target_payout_evalonly.txt.
