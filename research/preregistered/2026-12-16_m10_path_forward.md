# Forward record: market entry at 10:00 on path-agree days, 10–40 point 1:1 bracket (pre-registered 2026-12-16, before any forward data was read)

Founder 2026-12-16, after `or30_box_break_pts` (FAIL 0 of 4; the MARKET control was positive in every period): "yes add the 10:00 market
entry to the forward record and create a dedicated page".
A lead from a CONTROL of a failed test: MARKET 10 / 10 made +2.44 pts a trade, 64 % wins, t 3.29 on 170 days (2023-03 → 2026-03, years
already seen on bars). Nothing here changes a bot, a config or a rule.

## What is recorded (program m10_path_forward.py, nightly with `node-band-forward.timer`, Tue–Sat 01:40 ET)
Same day rule and fills as `or30_box_break_pts.py` (its `exit_pts` and gap table are executed, and every recorded trade is checked against it):
from the collector's Postgres NQ ticks, box = high / low of 09:30:00–09:59:59, path = (last print before 10:00 − first print) ÷ box height,
|path| ≥ 0.55 and its sign = the gap's side (09:30 open against the prior RTH close, bar cache).
MARKET: first print from 10:00:00 plus one tick of slippage. BREAK (reference): stop one tick beyond the box edge, by 11:30.
1:1 bracket T = 10, 20, 30, 40 points; target needs one tick through; stop fills at its print; flat at the last print before 12:00. Cost 0.25 pt.
Each session is computed once → `data/m10_path_forward/{trades.csv,done.json,report.md}`. Sessions from 2026-12-16.
PRIMARY = MARKET 10 / 10. MARKET 20 / 20 is read beside it.

## Judged once, on 2027-12-16
PASS if ≥ 30 primary trades, mean points after cost > 0 and one-sided t-test p < 0.10. Under 30: open one more year. Otherwise CLOSED.

## Side look (reported once, not counted)
`--backfill`: the same code over collector ticks 2026-09-22 → 2026-12-15 into `…/backfill/`. Those days were seen on bars with the
full-box bracket only; the fixed-point market entry on them has not been looked at.

## Limits
About 55 trades a year. Collector ticks, not Databento trades. A day needs ≥ 2,000 prints before and after 10:00 and a first print by 09:31.
