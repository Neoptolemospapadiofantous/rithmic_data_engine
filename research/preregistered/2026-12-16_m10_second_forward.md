# Forward record: the second trade at 20 / 20 on 10:00 signal days (pre-registered 2026-12-16, before any forward data was read)

Founder 2026-12-16, after `m10_second_trade` (FAIL 0 of 8; 20/20: 99 trades, 59 % wins, +3.17 pts, t 1.59, periods +0.66 / +9.37 / +1.12;
better than a random later gap-side entry at p 0.038): "yes add the second trade at 20/20 to the forward record".
A hindsight lead from a failed test. Nothing here changes a bot, a config or a rule.

## What is recorded (m10_path_forward.py, third record; same nightly service)
Signal day: gap side, 09:30–10:00 path ≥ 0.25. First trade: market at 10:00:00 + one tick, 10 / 10 (here flat 15:55, as in the test).
Second trade: the day's first cascade or gap-retest signal in the refreshed lists (`edge_lab_live/reports/{so_cascade,gap_or_retest}__full.wf_trades.csv`)
with an entry time at or after 10:00 AND after the first trade's exit, on the gap's side; a signal on the other side or while the first trade is open is skipped.
Market at the first print at or after it + one tick; 1:1 bracket, target one tick through, stop at its print, flat at the last print before 15:55, cost 0.25 pt.
Collector ticks 09:30–15:55 (Postgres, read-only). A session is recorded only once the lists' MANIFEST says their bars reach it; otherwise it waits for the next night.
Written to `data/m10_path_forward/second.csv` with the 20 / 20 result (PRIMARY) and the 10 / 10 and 40 / 40 results beside it. Sessions from 2026-12-16.

## Judged once, on 2027-12-16
PASS if ≥ 25 second trades, mean points after cost > 0 and one-sided t-test p < 0.10. Under 25: open one more year. Otherwise CLOSED.

## Side look (reported once, not counted)
`--backfill`: the same code over collector ticks 2026-09-22 → 2026-12-15.
