# A second trade after 10:00 on signal days (pre-registered 2026-12-16, before any run)

Founder 2026-12-16: "test a second trade after 10:00 on signal days".

## On record (NQ ticks 2023-03 → 2026-03, $5)
Signal day = gap side with the 09:30–10:00 path ≥ 0.25 (93 a year); the 10:00 entry 10/10 wins 63 %, +2.37 pts (t 4.16).
Re-entering by the clock or straight after an exit dilutes it to 54–55 % (m10_frequency_ladder). In daily_route_priority the cascade (30/30) and the
gap retest (40/40) earned only on signal days, same side (62 % / 60 %, +7.0 / +7.6 pts) — but most of those entries came BEFORE 10:00, so that split is partly hindsight.
NEW: only list signals that arrive at or after 10:00 on a signal day, taken as a second trade.

## Test (program m10_second_trade.py; entries and fills as daily_route_priority.py; `all_ticks/` 09:30:00–15:55:00 ET)
First trade: market at 10:00:00 + one tick on the gap's side, 10 / 10, as recorded.
Second trade: the day's first cascade or gap-retest list signal whose entry time is at or after 10:00 AND after the first trade's exit, on the gap's side
(a signal on the other side, or one that arrives while the first trade is open, is skipped and counted). Market at the first print at or after it + one tick;
1:1 bracket of 10 / 20 / 30 / 40 points, target one tick through, stop at its print, flat at the last print before 15:55, cost 0.25 pt.
Condition: ANY (whatever the first trade did) or AFTER WIN (only when the first trade closed positive). 4 brackets × 2 conditions = 8 cells.

## Verdict
A cell PASSES when: ≥ 30 second trades a year · win rate ≥ 55 % · mean points after cost > 0 in each of 2023-03→24-03, 24-04→25-03, 25-04→26-03 · t ≥ 3.0 ·
random-side p < 0.01 (1,000 draws) · mean above the CLOCK control, one-sided Welch p < 0.05. CLOCK control = on every signal day, a gap-side market entry at a time
drawn from the pool of all second-trade signal times (20 seeded draws a day, after the first exit), same bracket: it shows whether the list signal adds anything
to simply being long the gap side later on a signal day. VERDICT PASS if any cell passes. A pass earns a forward record only.

## Printed, not judged
Cascade and retest separately; the same second trade on days WITHOUT a 10:00 signal (list signals at or after 10:00); the day's combined result
(first + second) against the first trade alone: points a year, daily t, worst losing run, max drawdown; skipped counts; entry-time distribution.
Limits known before the run: 37 months; under ~100 second trades expected; the lists' signals were tuned on these years.
