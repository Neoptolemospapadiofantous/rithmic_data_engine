# 2026-10-31 — 1-minute VWAP-level system, traded 1–2 hours a day (founder: "has to be on the 1m because we want to take trades
# everyday … it can only be for 1H. so 1-2H a day we trade. we trade with VWAP levels ema for direction with the vwap or against the vwap
# depending on the day and test with trail or 1R or 2R and also profit lock")
Written before the run. NQ 1-min bars 2011 → 2026-10-16 (data/edge_lab/cache/NQ.csv), cost 1.0 pt per round trip, one position at a time.
**Windows** (entries inside, everything flat at the window end): W1 09:45–10:45 · W2 10:00–11:00 · W3 09:45–11:45 (2 h).
**Levels:** RTH VWAP from 09:30 and its volume-weighted SD; bands VWAP ± 1 SD. **Fast EMA:** 1-min EMA 9 vs EMA 21.
**Day type, decided once at the window start (known then):** TREND = path |price − 09:30 open| / RTH range ≥ 0.55 AND VWAP 30-min slope
≥ 0.2 SD the same way; otherwise RANGE.
**Modes:** WITH = trend logic every day · AGAINST = range logic every day · AUTO = trend logic on TREND days, range logic on RANGE days.
- Trend logic (with VWAP): side = the slope's side; a 1-min bar's low (long) / high (short) touches VWAP or the ±1 SD band on that side
  (within 0.15 SD), EMA 9 is on the trade's side of EMA 21, and the bar closes back on the trade's side of EMA 9 → enter next bar open.
- Range logic (against VWAP): a bar's high touches VWAP + 1 SD (short) or its low touches VWAP − 1 SD (long), EMA 9 crosses EMA 21
  toward VWAP on that bar or the next 3 → enter next bar open, aiming back at VWAP.
**Stop:** 1 tick beyond the touch bar's extreme, at least 0.02 × ATR14. **Exits:** 1R · 2R · TRAIL (no target; once +1R the stop moves
to entry, then trails 1R behind the best close). **Day lock:** none · stop for the day at +1R · at +2R (plus always stop after −2R).
**Discovery 2011-24, holdout 2025-26 once.** Controls on discovery: random direction (coin-flip side on the same entries, 500 seeds)
and random time (same day, random minute in the window, same side and stop, 500 seeds) — must beat both in ≥ 95 %.
3 windows × 3 modes × 3 exits × 3 locks = 81 cells → luck bar t ≈ 3.0. **PASS** = a cell with discovery t ≥ 3.0, both controls ≥ 95 %,
holdout > 0, AND its neighbours (same mode, other windows/exits) positive — else NOT FOUND.
Harness fix before any result: the VWAP slope is taken over min(30, minutes since 09:30) — the first run required 30 bars before a
09:45 window and produced no trades at all (no numbers existed to look at).

## Results (out/vwap_1m_window.txt, out/vwap_1m_window_gross.txt)
NOT FOUND. All 81 cells negative 2011-24 after cost (−4.2 … −6.1 pts/trade at today's ATR scale, t −6 … −28; 1–5 trades a day;
win 30–47 %). The cost there is 1 pt at each day's price scaled to today's ATR (heavier in early years), so the grid was re-run with
ZERO cost: every cell ≈ 0 before cost (−0.7 … +0.56 pts/trade, best t 1.64, far under the 3.0 bar); 2025-26 likewise ≈ 0 (−0.9 … +3.8).
WITH / AGAINST / AUTO, 1R / 2R / trail and the +1R / +2R day locks all land on ≈ 0 gross: there is no edge for costs or locks to protect.
