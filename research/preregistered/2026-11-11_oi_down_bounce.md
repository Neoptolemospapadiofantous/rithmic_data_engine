# Down day on rising open interest → next-day bounce (pre-registered 2026-11-11, POST-HOC hypothesis)

Founder: "we do 1-2". Source of the idea: the description table of futures_oi_price.py (2026-11-10): on ES, sessions after a down day
with rising open interest rose (+9.3 bp gross, t 2.8, 2010-19; +16.6 bp, t 2.7, 2020-26); NQ the same sign, weaker.
THE WHOLE HISTORY HAS ALREADY BEEN LOOKED AT for this pattern. So this test cannot confirm it; it can only knock it down or leave a
candidate for forward data. Best possible verdict: "candidate, forward only".
Program: research/programs/oi_down_bounce.py → out/oi_down_bounce.txt. Written before any of the checks below were computed.

## Rule
Data, open-interest definition, 09:00 ET cut, roll-zone exclusion and prices exactly as in 2026-11-10_futures_oi_price.md.
Session D qualifies when the previous session fell (09:30 open → 15:59 close < 0) and total open interest known at 09:00 of D rose
versus the previous session's. LONG the 09:30 open, exit the 15:55 close, no stop. Cost $5 (ES 0.10 pt, NQ 0.25 pt).

## Checks (all must hold for "candidate")
1. Net bp per trade > 0 on ES in 2010-19, 2020-26 and 2025-26, and on NQ in 2010-19 and 2020-26.
2. Open interest matters: ES mean return on qualifying days minus the mean on down days with FALLING open interest > 0 with
   Welch t ≥ 2 in 2010-19 AND in 2020-26 (otherwise it is just "buy after a down day").
3. Shuffle control: among down days, the open-interest sign shuffled inside each calendar year (1,000 runs): the real mean is above the
   95th percentile in 2010-19 and in 2020-26 (ES).
4. Not one or two years: ES positive in ≥ 60 % of calendar years 2011-26.
5. Not the weak-day long again: on ES, qualifying days that are NOT weak-close days (prior session's close in the bottom 30 % of its
   range, the IBS ≤ 0.3 definition) still have mean > 0 in both eras. Reported: share of qualifying days that are weak-close days.
Reported, no bar: the same rule held to the next session's open is NOT tested (prop accounts are flat by the close).
