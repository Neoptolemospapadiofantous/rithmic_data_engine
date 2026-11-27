# Re-check of the 2025-26 verdicts with the 2026-03-20 → 09-18 hole filled (pre-registered 2026-11-10)

Founder bought Databento NQ.c.0 / ES.c.0 ohlcv-1m for 2026-03-19 → 09-22 (docs/databento_pull_2026-11-10.md). The research caches
data/edge_lab/cache/{NQ,ES}.csv have no bars 2026-03-20 → 2026-09-18, so every "2025-26" figure of 2026-11-10 lacks six months.
Program: research/programs/hole_recheck.py → out/hole_recheck.txt. Written BEFORE any outcome on the hole months is computed;
never edited after (dated addenda only).

## Data step (no outcomes)
Merged copies in /media/theone/381C48C51C48803C/databento_20261110/cache_filled/{NQ,ES}.csv = every cache row unchanged + the new
rows whose minute the cache does not have (UTC ts_event → New-York wall-clock epoch of the bar start; buy_v = 0, unknown).
data/edge_lab/cache is NOT modified. Checks reported: overlap minutes (cache vs new) equal on o/h/l/c to the tick; price continuity at
both edges (same NQ.c.0 / ES.c.0 calendar-roll, unadjusted convention as the cache — if an offset is found it is reported and the
cache's convention applied); rows and RTH sessions added.

## Re-runs (same programs, same parameters, only the bar source changes)
(a) Arm F flags: data/flags_forward/wick_flag_replay config/abk_flags_config.json over the filled cache, 2010-06 → 2026-11.
    Report trades/yr, win rate, R/trade (R = (pts − 0.25) / |entry − stop|), $/trade for 1 NQ at $5, for 2025-26 unfilled,
    2025-26 filled, and the hole months alone (2026-03-20 → 09-18).
(b) Weak-day long and cascade: the generators inside research/programs/abk_monthly.py (computed from NQ.csv + VIX), run on the
    filled cache: trades, points/trade, net $/trade per MNQ at $5, same three slices.
(c) Launch sim: research/programs/launch_real_limits.py logic (MODE=path, deployed per-leg flattens, ETF real rules) with the
    filled bars and the filled-cache flag trades: Lucid Flex 3/1/3 (variant 4), ETF EOD 2/1/2 (variant 3) and their combo —
    % months paid, payouts/yr, blowups/yr, net $/yr, longest gap — for 2025-26 unfilled (must reproduce 67 % / +$21.2k),
    2025-26 filled, and the hole months alone (a fresh account started 2026-03-20; descriptive, six months).

## Question and rule (fixed now)
Do the six missing months change the 2025-26 verdicts? **HOLDS** = all of:
1. arm F R/trade in the hole months > 0;
2. the combo's 2025-26 % months paid with the hole filled is within 10 percentage points of the unfilled 67 %;
3. the combo's 2025-26 net $/yr with the hole filled > 0.
Otherwise **CHANGED**, with the leg(s) responsible named. No parameter is re-chosen on the filled data.
