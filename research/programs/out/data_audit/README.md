# Flag data audit — 2026-11-06 (founder: "make sure data are clean")
Scripts: research/programs/data_audit_flags.py, data_audit_flags2.py, data_audit_roll.py, data_audit_roll_effect.py, data_audit_holidays.py.

CLEAN
- data/edge_lab/cache/NQ.csv (5,238,192 bars) and ES.csv (5,483,551), 2010-07 → 2026-11-05: 0 out-of-order or duplicate timestamps,
  0 off-minute, 0 impossible OHLC, 0 prices ≤ 0, 0 off-tick closes, 0 bad buy volume, 0 jumps between consecutive bars. The few huge
  bars are real news minutes (CPI 08:30 2022, 2025-04-09 13:19 tariff pause).
- Cache vs Postgres bars_1m 2026-09-19 → 11-05: 45,270 common minutes, 0 price and 0 volume differences (4 newer minutes only in PG).
- ATR file (3,814 days) sorted, no duplicates, 16.6-809 pts. Earnings files: no duplicates, times by ET hour as expected (most 16:00).

HOLES (known, no trades on them)
- No data: 2015-09 (NQ, 22 weekdays), 2014-09-19 → 25, 2026-03-20 → 09-18.
- All 65 quarterly expiry Fridays have no RTH bars (NQ.c.0 calendar roll; 1 partial).
- 35 sessions with a few missing minutes, mostly roll weeks 2010-14 (366-384 of 390 bars) + 2026-09-21 (from 09:32) and 2026-10-28.

PROBLEM FOUND
- The session after each quarterly roll: the cache's gap (09:30 open vs the prior RTH close) carries the contract spread + the missing
  Friday — since 2023-12 +100 to +600 pts, always up (out/roll.txt). 32 arm D trades on those days; 10 may sit on the wrong side.
- Effect on the backtest: none that matters. Without post-roll days, holidays and short sessions, arm D is +0.260 / +0.463 / +0.350
  R per trade (vs +0.262 / +0.443 / +0.341). Holiday / half-day trades (57 in the replay) were already left out of every score (no ATR row).

LIVE RISKS (not data errors — the bot can meet what the backtest never traded)
- Roll: the collector subscribes the bare symbol "NQ" (src/client.cpp:706); Rithmic picks the contract. Our data starts after the
  September roll, so no roll has been seen. If "NQ" switches contract between two sessions, wf_gap's prior close is the old contract's →
  a fake gap on that day (≈ +250 pts at today's rates, up). Roll window 2026-12-10 → 12-18.
- Holidays / half days: the backtest has no trades on them; the dry bots will trade the thin sessions (next: 2026-11-26 Thanksgiving,
  11-27 half day, 12-24 half day).
