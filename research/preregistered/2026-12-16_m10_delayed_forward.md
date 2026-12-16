# Forward record: the 10:00 entry with a reachable fill, 1 s and 3 s late (pre-registered 2026-12-16, before any forward data was read)

Founder 2026-12-16, after `m10_entry_delay` (FAIL 0 of 20: gap side + path ≥ 0.25, 10 / 10 is 63 % / +2.37 pts at the first print at or after
10:00:00 and 52–53 % / +0.03 … +0.25 from 0.5 s on; an independent re-run gave +0.02 at 0.25 s): "yes add the delayed entries and commit the delay test".

## Why
The three records started today (`2026-12-16_m10_path_forward.md`, `_m10_path025_forward.md`, `_m10_second_forward.md`) fill at the first print at or
after 10:00:00 + one tick. That fill is not reachable by an order sent at 10:00:00, so a pass of those records would not show a tradable edge.
Their registered rules stand unchanged; from today their results are to be read as the INSTANT-FILL reference only.

## What is recorded (m10_path_forward.py, fourth record; same nightly service)
Signal day: gap side, 09:30–10:00 path ≥ 0.25 (prints before 10:00:00). Entry: market at the first print at or after 10:00:00 + D + one tick,
D = 0, 1 and 3 seconds (collector ticks, sub-second stamps). Bracket 1:1 of 10 and of 20 points, target one tick through, stop at its print,
flat at the last print before 12:00, cost 0.25 pt. Written to `data/m10_path_forward/delayed.csv`. Sessions from 2026-12-16.
PRIMARY = D 1 s, 10 / 10. Beside it: D 0 (reference), D 3 s, and 20 / 20.

## Judged once, on 2027-12-16
PASS if ≥ 40 primary trades, mean points after cost > 0 and one-sided t-test p < 0.10. Under 40: open one more year. Otherwise CLOSED.
The expectation stated now, from the backtest: the primary does NOT pass (≈ 53 %, ≈ +0.2 pts).

## Side look (reported once, not counted)
`--backfill`: the same code over collector ticks 2026-09-22 → 2026-12-15.
