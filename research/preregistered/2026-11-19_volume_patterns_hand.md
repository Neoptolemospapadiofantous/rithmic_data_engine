# Volume patterns as a filter on the two hand trades (pre-registered 2026-11-19, before the run)
Founder, while the parameter grids of 2026-11-19_param_grid_faster_trigger were running: "and also include volume patterns maybe".
Kept OUT of those grids (their cells were fixed before the run); this is its own test. Program research/programs/volume_patterns_hand.py →
out/volume_patterns_hand.txt. Bars data/edge_lab/cache/NQ.csv (1m; column 7 = aggressor buy volume, present from 2023-03).

Already closed in the ledger: relative volume on ORB / the cascade / flags (2026-10-31, 2026-10-18, flag_filters), flag volume and 49
inside-candle order-flow features on flags (2026-10-24 sweep: none confirmed), volume + range bars (vol_range_bias), order flow on big
bars, overnight volume shocks, the MBO book at the break. Volume has never been tested on the 10:00 momentum trade, and never as these
simple "pattern" rules on arm F's own trade list.

Trades: flags = the 3,068 arm F trades (out/flags_abkcfg_trades.csv), net R = (pts − 0.25) / |entry − stop|. 10:00 momentum = the /flags
card's signal with the passed ATR scale-out, net R per signal day (the base of 2026-11-19_m10_stop_placement). Everything is read at the
close of the minute BEFORE entry. RVOL(m) = RTH volume from 09:30 to that minute ÷ the mean of the same span over the previous 20 sessions.

Each rule is a SKIP rule, judged alone, on each trade:
- V1 QUIET DAY: RVOL < 0.8 → skip
- V2 BUSY DAY: RVOL > 1.3 → skip
- V3 VOLUME NOT DRYING UP: mean volume of the last 3 minutes ≥ the mean of the 6 minutes before them → skip
  (the textbook flag has a pullback on falling volume; for the 10:00 trade it reads "volume is not fading into 10:00")
- V4 CLIMAX BAR: one of the last 3 minutes has volume ≥ 2.5 × the mean of the 20 minutes before it → skip
- V5 VOLUME AGAINST (all years, proxy): over the last 15 minutes, the volume of minutes that closed in the trade's direction is < 50 %
  of the volume of all minutes that closed up or down → skip
- V6 AGGRESSORS AGAINST (2023-03 →, real buy / sell volume): over the last 15 minutes the share of aggressor volume on the trade's
  side is < 50 % → skip; periods 2023-24 and 2025-26 instead of 2010-19 and 2020-26.
12 looks (6 rules × 2 trades). PASS (the 2026-11-10 filter rule): skipped trades' net R < 0 in BOTH periods (2010-19 and 2020-26; V6: 2023-24
and 2025-26), kept > all in both, 2025-26 kept ≥ all, and total R kept ≥ 90 % of all trades' total in the later period. About half a
false PASS is expected by chance; one isolated PASS is a lead. Description only: net R by RVOL fifth for both trades.
