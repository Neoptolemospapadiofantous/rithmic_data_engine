# The 09:30–10:00 long scalp with LIMIT entries, on order-by-order data — pre-registered 2026-12-09 05:25 ET, before any run

Founder 2026-12-09: "yes test it with limit entries. also the fee is like for 2 NQ 5-10 usd only."
The setup is the third-best cell CHOSEN ON 2010-19 in research/preregistered/2026-12-09_scalp_conditions.md (not a hindsight pick):
09:30–10:00, LONG, at a 1-minute close with (close − EMA 20) > 1 × ATR14(1m), 10-minute efficiency > 0.6, close above VWAP(18:00) + 1 SD,
minute volume > 1.5 × its 20-minute average. Target 1.5 × ATR14(1m), stop 1.5 × ATR14(1m), out after 30 minutes. It made +1.76 points
gross on 2020-26 and −0.49 at 2.25 points of cost — of which 2.0 points were assumed SLIPPAGE (4 ticks a side) and 0.25 the fee.

This test replaces the assumed slippage with fills from the tape: NQ.c.0 trades + top-of-book quotes rebuilt from the owned Databento
order-by-order files, 2023-03 → 2026-03 (…/databento_20261110/open_ticks, 13:25–15:40 UTC of every day). Signals from the 1-minute cache
as before. One position (or working entry) at a time. Order sent 250 ms after the signal minute closes. Fee: 5.76 USD a contract round
trip = 0.288 points (measured on the account 2026-12-08; the founder's "5-10 USD for 2 NQ" is 0.125–0.25 points — also printed).
  M  market: buy at the ask standing 250 ms after the close.
  L  join the bid: buy limit at that bid, queue ahead = the displayed bid size; filled when a trade prints BELOW the limit, or when
     sell-aggressor volume traded AT the limit after placement exceeds the queue ahead (cancellations ahead of us are ignored —
     conservative). Cancelled after 60 seconds unfilled.
  P  pullback: buy limit 0.25 × ATR below that bid; filled only when a trade prints below it; cancelled after 180 seconds.
Exit, all three: target = resting sell limit, filled when a trade prints ABOVE it; stop = stop-market, triggered by a trade at or below
it and filled at the bid standing then (never better than the stop); at 30 minutes, the bid.

PASS for L or P (two looks, so the bar is t ≥ 2.3 on daily sums): ≥ 300 filled trades, net of the 0.288-pt fee > 0, positive in both
halves (2023-03 → 2024-08, 2024-09 → 2026-03), and a higher mean than M on the same period. Printed whatever the verdict: fill rates,
what the UNFILLED signals would have made at market (adverse selection), measured entry and stop slippage, results at the founder's fee.
Program research/programs/open_scalp_limit.py → out/open_scalp_limit.txt.
