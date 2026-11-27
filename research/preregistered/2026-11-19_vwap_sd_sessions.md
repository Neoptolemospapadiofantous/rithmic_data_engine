# VWAP ± SD bands in every session — continuation, band walk, reclaim; and as a filter on the two hand trades (pre-registered 2026-11-19, before the run)
Founder: "check each session the SD on the vwap if we can test anything to see ways to improve or get new edges". Program
research/programs/vwap_sd_sessions.py → out/vwap_sd_sessions.txt. Bars data/edge_lab/cache/NQ.csv and ES.csv (1m, 2010-26, ET epochs).

Already closed in the ledger (not re-run): FADING the bands — overnight fade grid (2026-11-08), the EMA 7/21 wave and its entries / filters /
hours / days (2026-10-26…28), NY 2 / 2.5 SD fade (hiwr_prop), range-day ±1.5 SD fade (2026-10-18), flags by distance from VWAP in terciles
(2026-11-10 skip filter). The description in session_mr (2026-10-26) left ONE untested lead: after the first ±1 SD touch price reaches
±2 SD before VWAP 57 % of the time in London since 2021 and 58-61 % in NY after 11:00 — the CONTINUATION side. This file tests that side.

VWAP = Σ typical × volume / Σ volume, SD volume-weighted, values of the signal minute (known at its close). Anchors and windows (ET):
Asia = anchor 18:00, events 18:30-02:00, flat 02:00 · London = anchor 18:00 (carried), events 02:00-09:00, flat 09:25 ·
NY open = anchor 09:30, events 09:45-11:00, flat 15:55 · NY rest = anchor 09:30, events 11:00-15:00, flat 15:55.
One trade per window per session: the FIRST qualifying event. Entry at the next minute's open; stop is checked before the target inside a
minute. R = |entry − stop|; trades with R < 2 pts (ES 0.5) are dropped. Cost $5 a contract = 0.25 pt NQ, 0.10 pt ES, charged in R.

- T1 BREAK OF 1 SD: first 1m close beyond ±1 SD whose previous close was not beyond it → trade AWAY from VWAP; target the ±2 SD
  price of the signal minute, stop the VWAP price of the signal minute. (The fade is this trade's mirror minus two costs — not a separate look.)
- T2 BREAK OF 2 SD: the same at ±2 SD → target ±3 SD, stop the ±1 SD price.
- T3 BAND WALK: first time 3 consecutive closes are beyond ±1 SD → with them, stop the VWAP price of the signal minute, no target, flat
  at the window's time.
- T4 VWAP RECLAIM: after a close beyond ±1 SD on one side in this window, the first close back across VWAP → trade toward the OTHER
  side; target that side's 1 SD price, stop the 1 SD price it came from.
16 cells (4 tests × 4 windows) on NQ. PASS (per cell): mean net R > 0 in 2010-19, 2020-24 AND 2025-26; t ≥ 3 on 2020-26 (16 looks);
and ES net R > 0 in 2010-19 and 2020-26. Anything short of all three is FAIL; "positive on NQ since 2020 only" is reported as a lead.

Filters on the two hand trades, z = (last close − VWAP) / SD on the trade's side at the minute before entry, NY 09:30 anchor:
- F1 flags with z < 0 (wrong side of VWAP) → skip · F2 flags with z > 2 (beyond 2 SD, stretched) → skip
  (the 3,068 arm F trades, out/flags_abkcfg_trades.csv, net R at 0.25 pt)
- M1 10:00 momentum days with z < 1 → skip · M2 days with z > 2 → skip
  (the /flags card's signal, exit = the passed ATR scale-out, net R per signal day; the base of 2026-11-19_m10_stop_placement)
Filter PASS (the 2026-11-10 rule): skipped trades' net R < 0 in 2010-19 AND 2020-26, kept > all in both, 2025-26 kept ≥ all, and total R
kept ≥ 90 % of all in 2020-26. Description only: R by z bucket for both trades.
