# What marks a runner day before 09:30 — pre-registered 2026-12-06, before any run

Founder 2026-12-06: "run the trend day test" (backlog 2026-11-30 item 12, parked with the paused research desk). Question: is there
a reading known BY 09:30 that marks the days on which the evaluation's flags run, so the bot trades those days only?

Already judged on this list and NOT re-run: gap size, expiry week, overnight range, VIX level and term structure, after a trend /
range day, FOMC and NFP days, each weekday, month start / end (eval_abc group C); the nine session hand-off reads (2026-11-08);
compression (2026-11-24); daily macro regimes (2026-11-26).

Frame = eval_abc.py unchanged (fresh Lucid Pro 50K evaluation, live rule, starts MAIN 2021-11-26 → 2025-10-31 and RECENT
2025-11-03 → 2026-09-30); a read trades only the days where it is true. Program research/programs/trend_day_markers.py →
out/trend_day_markers.txt.

## Judged: 7 reads, each known at 09:30 (gap = 09:30 open − prior session close)
- T1 pre-market volume (04:00 → 09:29) above its 20-session mean.
- T2 the pre-market move (04:00 open → 09:29 close) is on the gap's side.
- T3 pre-market range (04:00 → 09:29) above its 20-session median.
- T4 the gap continues yesterday's session (same sign as yesterday's close − open).
- T5 the gap is with the 50-session trend (yesterday's close above its 50-session mean and gap up, or below and gap down).
- T6 yesterday closed in the gap-side third of its range.
- T7 yesterday was a narrow session (range ≤ 0.7 × ATR14).

## Decision rule (eval_abc's own `judge`, unchanged)
RECOMMENDED only if ALL hold: pass rate ≥ LIVE + 5 points on MAIN and on RECENT; median sessions ≤ LIVE + 5; ≥ LIVE in at least 4
of the 5 start years; above the 95th percentile of random day sets of the same size. Seven reads are judged: about one in three
such rounds would show a lucky pass on one period, which is why both periods, the years and the random sets are all required.
Printed, not judged: for each read the share of flag days with a winning flag, true days against the rest, both periods.

VERDICT: PASS n of 7 / FAIL. A pass is a candidate for a dry-run day filter, nothing more.
