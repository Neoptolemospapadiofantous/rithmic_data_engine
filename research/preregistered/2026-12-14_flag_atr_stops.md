# ATR-based stops on the live 1-minute flag rule (pre-registered 2026-12-14, before any run)

Founder, 2026-12-14 07:2x ET, after hearing that the flag stop is one tick past the flag candle and does not use ATR:
"can we test the atr + 10% or 15%". The wording allows three readings; all three are tested, two sizes each (6 variants).

- **A. chart ATR plus 10 % / 15 %**: stop 1.10 × / 1.15 × the rule's average 1-minute bar (engine feature `avg_bar`) from the entry.
- **B. the flag stop 10 % / 15 % wider**: the wick stop's distance × 1.10 / 1.15.
- **C. 10 % / 15 % of the day's ATR**: stop 0.10 × / 0.15 × ATR14 (prior 14 full sessions' 09:30–16:00 range) from the entry.

Base: the standard evaluation rule (gap side, 09:30–11:00, ≤ 2 flags, skip earnings / CPI / Fed / expiry week, small-gap limit
from `inputs_20261214/gap_limit_full.csv`, wick stop, skip wick stops > 40 pts, target 2 × pole), replayed by
`wick_flag_replay` with the real engine, one position at a time, 2011-07 → 2026-12-11, complete cache
(`edge_lab_live/cache`). Only the stop price changes; flags taken and target prices do not, except that a longer-lived first
trade can block the second flag. Cost 0.25 pt a trade. Periods P1 2011-07–2018, P2 2019–2024, P3 2025–2026-12-11.

**Bar (per variant):** PASS only if, in each of P1, P2 and P3, total net points > base AND net points per point risked
(Σ net pts ÷ Σ stop pts) ≥ base. Verdict = PASS n of 6.

Known before the run: stop buffers of 2 and 4 ticks failed (2026-11-07 battery 12, D1a / D1b); wider stops failed at the
account level (2026-11-30 eval_pass_levers, FAIL 0 of 7). Expectation: fail. No live rule changes from this run.

Program: flag_atr_stops.py → out/flag_atr_stops.txt
