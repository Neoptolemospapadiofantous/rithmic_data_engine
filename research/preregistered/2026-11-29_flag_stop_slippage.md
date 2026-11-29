# Real entry and stop fills on the flags at 2 NQ, from the MBO trades (pre-registered 2026-11-29, before any run)

Founder: "ok what else can we do with mbo data" → "yes".

## Why
The evaluation trades the 1-minute flags at 2 NQ with a buy-stop entry 1 tick past the wick candle and a stop 1 tick past the wick —
where stops cluster. Every account simulation (`pass_big_fund_small.py` S1) assumes 1 tick of slippage on the entry and 1 more on a
stop exit. Live (2026-11-03, 34 exchange-stop exits, ORB, small size): mean +1.4 ticks, median 1, p90 2. Is 1 + 1 tick honest for
these flags at 2 contracts?

## Data and method
Flags: the stored deployed-rule list `out/flags_abkcfg_trades_filled.csv` (date, side, signal minute, entry, stop, reason), sessions
2023-03-01 → 2026-03-18 (the owned GLBX NQ MBO, `bot/data/raw/mbo/<yyyy-mm>.dbn.zst`, replayed by `hist::MboFeed` as the trade stream;
one pass per month). Program `research/programs/flag_stop_slippage.cpp`.
- Entry: from the signal minute's start (ET), the first trade at or beyond the entry price on the trade's side triggers the buy (sell)
  stop; the fill = the volume-weighted price of the first 2 contracts traded at or beyond the entry price from that trade on.
  Entry slip = (fill − entry) × side ÷ 0.25 ticks.
- Stop exit (reason = stop only): after the entry fill, the first trade at or beyond the stop triggers; fill = VWAP of the first 2
  contracts at or beyond the stop from that trade on. Stop slip = (stop − fill) × side ÷ 0.25 ticks.
- Target exits are limit orders: not measured. A flag whose entry or stop cannot be found in the MBO trades (data gap) is counted and
  left out.

## Verdict
HONEST if mean entry slip ≤ 1.0 tick AND mean stop slip ≤ 1.0 tick (the model); else UNDERSTATED, with the measured means. Printed
with the verdict: median, p90, p99, share > 2 ticks, per year; and the cost of the measured slip in R per flag
(Δticks × 0.25 ÷ mean stop distance) next to the flags' +3.35 pts / flag net edge. No rule changes from this run; an UNDERSTATED
result means the account simulations get re-run with the measured slip.

Output: out/flag_stop_slippage.txt (+ out/flag_stop_slippage.csv, one row per flag).
