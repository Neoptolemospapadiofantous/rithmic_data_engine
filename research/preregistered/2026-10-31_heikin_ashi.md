# 2026-10-31 — Heikin-Ashi on NQ (founder: "what about hikenatchy")
Written before the run. Never tested before here. NQ 1-min bars 2011 → 2026-10-16; 5-min bars built from them. HA: close = (o+h+l+c)/4,
open = (prev HA open + prev HA close)/2, high/low = max/min with the real high/low.
SIGNAL: a STRONG HA candle (bull: HA close > HA open and no lower wick, i.e. HA low == HA open; bear mirrored) after ≥ 2 HA candles of the
other colour → enter at the NEXT REAL bar's open in its direction. Entries 09:45–11:30 ET, one position at a time, several a day allowed,
flat 15:55. STOP 1 tick beyond the signal bar's REAL low/high (≥ 0.02 ATR14).
FILTERS: none · VWAP 30-min slope with the trade (≥ 0.2 SD) · EMA 9 vs 21 on the same timeframe with the trade.
EXITS: HA colour flips back (exit next real open) · 2R target · hold to 15:55 (stop only).
2 timeframes × 3 filters × 3 exits = 18 cells → luck bar t ≈ 2.4. Cost 1 pt per round trip (results also before cost and in R).
Control: random direction (same entries/stops, coin-flip side, 500 seeds). Discovery 2011-24, holdout 2025-26 once.
PASS = a cell with discovery t ≥ 2.4 in R after cost, beats random direction ≥ 95 %, holdout > 0, and same-timeframe neighbours positive.
ILLUSION CHECK (reported, not tradable): the same tf-1 rule filled at the HA close instead of the real price.

## Results (out/heikin_ashi.txt) — NOT FOUND
All 18 cells negative after cost in 2011-24 (R/trade −0.05 … −0.58; best t −0.48). Before cost: 1-min ≈ 0 (−0.14 … +1.03 pts/trade),
5-min small (+0.5 … +3.3 pts/trade, only with the hold-to-15:55 exit = the day's trend, not the candle). Win rates 7–36 %. 2025-26 ≈ 0.
Illusion check: filling at the Heikin-Ashi close (a price that never traded) turns the 1-min rule's −0.08 into +1.77 pts/trade gross —
the classic Heikin-Ashi backtest artefact; real fills remove it.
