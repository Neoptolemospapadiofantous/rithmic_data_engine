# A range measured while it forms — is it useful for the flags? (pre-registered 2026-11-19)

Founder: "can we be calculating a range while forming so we can utilize to see if we are in a range or not".

## Definition (causal, updates every minute)
RANGE AGE at minute t = the longest run of 1-minute bars ending at t (same RTH session) whose total high-low span is
≤ 0.20 × ATR14 (ATR14 = mean of the prior 14 RTH ranges). The box is that run's high and low.
State: MOVING age < 10 min · FORMING 10-19 · IN RANGE ≥ 20 · OLD RANGE ≥ 40.
## Looks (two)
1. Description: share of RTH minutes in each state, by period; how a range ends (the bar that closes outside the box):
   the move over the next 30 minutes in the break's direction, in ATR, vs the same statistic at random minutes.
2. Flags: R per flag (current rule, base exit, $5) by the state one minute before the entry.
   A state is a FILTER only if it loses (< 0 R) in all of 2010-19, 2020-24, 2025-26 with ≥ 40 flags per period; it is a
   SIZE HINT if it is below the other flags by ≥ 0.15 R in all three periods. Otherwise it is a read for the chart only.
No other band widths or thresholds after this run.
