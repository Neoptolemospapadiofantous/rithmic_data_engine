# Arm F flags: opposing levels ("reversal zones") between entry and target — enter or skip? (pre-registered 2026-11-10)
Founder: "targets or reversal zones … to know if I should enter or not on the flag". Program research/programs/flag_room_zones.py
→ out/flag_room_zones.txt. Trades: out/flags_abkcfg_trades.csv (config/abk_flags_config.json replayed, 3,068 trades 2010-26).
Levels known at the entry minute, on the far side of the entry in the trade's direction (above for longs, below for shorts):
prior RTH high/low/close, overnight high/low (18:00–09:29), 09:30 open, opening range 09:30–09:44 (from 09:45), RTH high/low so far
(before the entry bar), RTH VWAP, round 100s. R = |entry − stop|. Room = distance to the nearest such level, in R.
Rules (fixed, each judged alone):
- Z1 BLOCKED: a level lies within 1 R of the entry → skip
- Z2 SHORT ROOM: the nearest level is closer than the target (2× pole) → skip
- Z3 AT A ZONE: the entry is within 0.25 R of a level ahead (buying right under resistance / selling right on support) → skip
- Z4 CLEAR: no level at all between entry and target → the only ones taken
PASS: skipped trades' net R/trade < 0 in 2010-19 AND 2020-26, kept trades' R/trade higher than all trades in both, 2025-26 kept ≥ all,
and total R kept ≥ 90 % of all trades' total in 2020-26 (a filter that throws away the edge fails). Net R = pts/R − 0.25 pt cost/R.
