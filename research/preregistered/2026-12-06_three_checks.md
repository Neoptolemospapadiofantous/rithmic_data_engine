# Three checks on decisions already made — pre-registered 2026-12-06, before any run

Founder 2026-12-06: "run 1 to 3". These check what is already live or chosen; none proposes a new rule.

## Check 1 — the Fed-day skip through the pass-rate model
Live since 2026-12-06 on per-flag evidence (4 winners in 70 flags, all four periods). Model: the list-based Lucid Pro 50K
evaluation of day_filter_oos.py (every-day rule, $40 a point, skip a stop over 40 points). Fed days = config/skip_days/fomc.txt.
Periods 2011-08 → 2016-12, 2017-01 → 2021-10, 2021-11 → 2026-09.
SUPPORTED if in all three periods the pass rate with the skip is not lower than without it AND the Fed-day flags' net dollars are
negative. Printed: the pass rates, the dollars, and where the skip sits among 200 random skips of the same number of days.

## Check 2 — last entry at 11:00 from the account's current room
Frame = eval_from_962.py unchanged (balance −$220.00, level −$1,182.20; path-based; MAIN 2021-11-26 → 2025-10-31, RECENT
2025-11-03 → 2026-09-30). BASE = the live rule tonight (limit 40, day filter on). Variant: flags entered at or after 11:00 do not
exist for the bot (no slot used). Also printed without the day filter.
WORTH DOING if the pass rate is not lower in both periods AND the share of attempts dead on the first losing day is not higher.

## Check 3 — the funded book inside the day
Book: flags 1 MNQ + the 10:00 hold 1 MNQ (worst END-OF-DAY drawdown $1,796). Lucid's level moves at the close but an account is
lost when the balance touches it at any moment. Bound used: inside a day every trade of that day is taken at its worst point at the
same time — a flag at its full stop (stop distance + costs), the hold at its recorded worst excursion. One funded account started
on every book day 2010-07 → 2026-12 (the Stages page's funded rules, payouts included).
SAFE if no account touches the level under this bound. Printed: the share that do, the worst intraday distance to the level, and
the same for the hold at 2 MNQ alone.

Program research/programs/three_checks_20261206.py → out/three_checks_20261206.txt. Nothing changes the bot.
