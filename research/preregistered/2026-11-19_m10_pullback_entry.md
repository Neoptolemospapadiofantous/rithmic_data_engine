# 10:00 momentum — enter on a pullback to an EMA or a VWAP band instead of at the market? (pre-registered 2026-11-19, before the run)
Founder: "what about 10:00 momentum: scale entering on an ema or a vwap sd". Program research/programs/m10_pullback_entry.py →
out/m10_pullback_entry.txt. Bars data/edge_lab/cache/NQ.csv (1m, 2010-26).
Signal (the /flags 10:00 card's rule, ui/routers/wickflags.py _m10_day): at the 09:59 close, the last 45 one-minute moves have efficiency
ratio ≥ 0.30 and the close is on that side of the 09:30-09:59 VWAP and of the 09:30 open. d = the move's side.
Exit, the same for every entry (the scale-out that passed 2026-11-12_scaleout_atr_target): R = 0.15 × ATR (ATR = mean RTH high − low of the
previous 14 sessions); stop 1 R from the fill; half off at +1 R; the other half's stop to the fill price once +1 R traded, held to the
15:54 close. Stop is checked before the target inside a minute; in the minute a LIMIT fills only the stop is checked (conservative).
Cost 0.25 pt per contract ($5). Result = net points per contract PER SIGNAL DAY — a day the limit never fills counts as 0.

Entries (limit levels are the PREVIOUS minute's values, so they are known before the order; if the minute opens at or through the level the
fill is that open):
- A0 market at the 10:00 open (base)
- A1 limit at EMA 9 (1m closes) · A2 limit at EMA 20
- A3 limit at the 09:30 VWAP · A4 limit at VWAP + 1 SD on the trade's side · A5 limit at VWAP − 1 SD (the far side)
  each with the order alive to 10:30 (w30) and to 11:30 (w90) → 10 limit variants
- S1 scale in: half at the 10:00 market, half at the EMA 9 limit (w30) · S2: half at market, half at the VWAP limit (w90);
  an unfilled half counts as 0 for that half.
PASS (per variant): net pts per signal day ≥ A0 in 2010-19 AND above A0 in 2020-24 AND in 2025-26, and the paired day-by-day difference
vs A0 over 2020-26 has t ≥ 2. Twelve looks: about half a false PASS by chance — one isolated PASS is a lead, not a rule.
Printed without a verdict: fill rate, net pts per FILLED trade, and what the unfilled days earned at the market (the cost of missing).
