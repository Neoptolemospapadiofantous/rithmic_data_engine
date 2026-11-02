# 2026-10-31 — VWAP/SD zone + fast-EMA direction + 1-minute flag entry + day lock (founder, in his words: "we use the vwap and SD as
# places of interaction and demand", "then fast ema to see direction", "then bull flag on the 1m to enter", "then trade with a profit
# lock on the day", "or winning streak on the day", "there should be some sort of edge on this")
Written before the run. NQ, NY 09:45–15:00 entries, flat 15:55, cost 1 pt, one position at a time, up to 5 trades a day.
- DIRECTION: 5-min EMA 9 vs EMA 21 (long only when above, short only when below).
- ZONE: the lowest low (long) / highest high (short) of the last 10 one-minute bars is within 0.15 × VWAP SD of VWAP, VWAP+1 SD or
  VWAP−1 SD (RTH-anchored VWAP; values at the decision bar).
- ENTRY (1-min flag): pole = close 7 bars ago − close 13 bars ago ≥ m × ATR14 (m ∈ {0.02, 0.04}) in the trade direction; flag = the 5
  bars before the last are ≤ 0.6 × pole tall; break = the last 1-min bar closes beyond the flag's high (long) / low (short). Market in.
- STOP 1 tick beyond the flag's far side; TARGET rr ∈ {1.5, 2}.
- Variant A = the above; variant B = A + VWAP 30-min slope with the trade ≥ 0.2 SD (today's finding).
- DAY RULES on the walk-forward trades (applied after, in time order): all trades · stop after the first winner (profit lock) · stop after
  2 winners in a row (streak) · stop once the day is ≥ +1R · each also with "stop after 2 losers".
PASS (A or B) = edge_lab PASS at max 5 trades/day, AND 2025-26 net > 0. A day rule is ADOPTED when it raises points per day (all
sessions) in 2011-18, 2019-24 AND 2025-26. Complements: zone NOT touched (zfl_*_nozone) to see if the zone matters.

## Results
All FAIL AT SCREEN (every variant loses, 2010-24): zone + EMA + 1-min flag −3.37 pts/trade (PF 0.61); + VWAP slope −2.11; zone NOT touched
−0.43 / −1.12. Best-variant trades by period, pts/day: A −0.6 / −2.2 / +3.3, B −0.6 / −5.0 / +15.6 (2011-18 / 2019-24 / 2025-26). Day
rules (stop after first win, after 2 wins, at +1R, stop after 2 losers) change nothing — ~1.1 trades a day, so a lock rarely binds.
1-minute entries lose to the 1-pt cost, as every 1-minute test before (2026-10-17 pa1m: 4–10× too small).
