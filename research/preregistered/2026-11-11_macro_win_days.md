# Macro day setups with a green-day bracket (pre-registered 2026-11-11, before any run)

Founder: "find more ways to have macro strategies that give us winning days thats it".

## Known before (do not re-litigate)
Macro inputs as DIRECTION signals mostly failed (bonds / ZN, dollar, crude, 10y read: "Other markets and macro inputs" 24 FAIL);
calendar effects mostly failed (46 FAIL); the weakness × VIX long works. New here: the same day-level inputs traded with a
GREEN-DAY bracket (stop 0.20-0.30 ATR, target 0.10 ATR → a coin wins 67-75 %), which no earlier macro test used.

## Specs (research/ideas/mac_*.json; one decision at the 09:30 open from information known before it; one trade; flat 15:55)
1 mac_vts_back   VIX / VIX3M ≥ k (1.00, 1.05) → long            (backwardation = fear peak, rebound)
2 mac_vts_calm   VIX / VIX3M ≤ k (0.85, 0.90) and open > SMA50 → long (calm uptrend)
3 mac_vixcrush   VIX fell ≥ k yesterday (5 %, 8 %) → long          (risk-on continuation)
4 mac_vixspike   VIX rose ≥ k yesterday (10 %, 15 %) → long        (fade the scare)
5 mac_y10        |10-year yield change| ≥ k bp (5, 8) → against the yield move (yields up → short)
6 mac_usd        |broad dollar change| ≥ k % (0.4, 0.6) → against the dollar move
7 mac_vvix_hi    VVIX ≥ k (110, 120) → long                          (vol-of-vol extreme, rebound)
8 mac_month_turn last trading day of the month or first 3 → long    (turn-of-month inflows)
9 mac_prehol     the session before a market holiday → long
10 mac_trend200  open above SMA200 and yesterday up → long; below and down → short (regime continuation)
11 mac_fomc      FOMC announcement day → long
Bracket in every spec: stop = sk × ATR (sk 0.20, 0.30), target = 0.10 ATR (target R = 0.10 / sk). Cost $5 = 0.25 NQ pt
(edge_lab's robustness also re-runs at × 1.5). from 2010-07, to 2024-12-31 (2025-26 sealed).

## Verdict (fixed now)
A spec PASSES if edge_lab's verdict is PASS (screen, walk-forward, controls on direction + (time or day), robustness, prop fit) AND its
walk-forward win rate (= green days, one trade a day) is ≥ 70 %. 11 specs → a lone pass with walk-forward t < 2.8 is a candidate only.
Each pass gets ONE look at the sealed 2025-26 holdout (≥ 20 trades, net > 0, win ≥ 70 %). Nothing goes on the page or a book from this
alone.

## Result 2026-11-11 (after the run; rules unchanged) — 0 of 11 pass, no holdout look taken
edge_lab (data/edge_lab/reports/mac_*.md), walk-forward 2011-24 at $5: every spec shows 71-78 % green days — the bracket's geometry —
but none clears the gates. Closest: mac_vts_back (VIX in backwardation → long) 123 trades, 78 % win, +5.1 pts/trade, PF 1.54, t 1.78;
controls beat random day 100 % and time 98 % but random DIRECTION only 86 % (need 95 %) — those days are volatile, either side pays,
i.e. the known volatility bet again. mac_vvix_hi 74 %, +2.6, t 1.40 (direction 57 %); mac_usd 74 %, +1.4, t 0.72; mac_vixspike 73 %,
+1.2, t 0.60. Lose or ≈ 0: mac_y10 −0.4, mac_trend200 −1.1, mac_vixcrush −1.5, mac_prehol −3.4, mac_fomc −7.0, mac_month_turn +0.03,
mac_vts_calm +0.02. The 2025-26 holdout stays sealed (nothing passed).
