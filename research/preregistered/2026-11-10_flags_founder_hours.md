# Arm F gap-side flags inside the founder's trading hours (pre-registered 2026-11-10)

Founder: "I only trade on those times" (09:30–11:30 and 15:00–16:00 ET, the two busiest windows) → "test all".
Program: research/programs/flags_founder_hours.py → out/flags_founder_hours.txt. Written BEFORE the run; not changed after.

## Known before writing this
The deployed config (config/abk_flags_config.json, `wf_from 0` / `wf_to 120`) already enters only 09:30–11:30, so an
ENTRY filter changes nothing (out/flags_abkcfg_trades.csv: first entry 09:37, last 11:30, 0 outside). What the hours do
change is the HOLD: a flag still open at 11:30 runs unattended to its stop / 2× pole target / 15:55. So the test is the exit.

## Data
NQ: out/flags_abkcfg_trades.csv (3,068 trades, 2010-07 → 2026-11, the deployed config replayed by
data/flags_forward/wick_flag_replay). Exit minutes are re-derived by walking the 1-minute bars of
data/edge_lab/cache/NQ.csv from the entry minute (stop first when a bar holds both — the replay's own order); the walk must
reproduce the CSV's exit reason on ≥ 95 % of trades or the test is void.
ES: the same replay binary run on data/edge_lab/cache/ES.csv (config unchanged, points native to ES).
Cost $5 per contract (NQ 0.25 pt, ES 0.10 pt). Results per 1 NQ (or 1 ES) per flag, unscaled points.

## Arms
- ALL   — the deployed rule as is (hold to stop / target / 15:55).
- H1130 — flat at 11:30: any flag still open at the 11:30 bar exits at that bar's open.
- H1130+PM — flat at 11:30, and a flag that was flattened at 11:30 is NOT re-entered (no new rule); reported only as the
  share of ALL's P&L earned after 11:30 (what leaving at 11:30 gives up), split 11:30–15:00 vs 15:00–16:00.

## Per period (2010-19, 2020-26, 2025-26; ES 2010-26)
trades/yr, net $/trade, PF, win rate, net/yr, t (net per trade). Then the launch sim (abk_allfirms.py / abk_combo.py
logic, MODE path, legs scaled to today's ATR): Lucid Flex 50K 3/1/3, ETF EOD 50K 2/1/2 and the pair, with the flag leg =
ALL vs H1130; W and K unchanged (both hold past 11:30 — reported as such), plus K flat at 11:30 as an extra row.

## PASS ("flat at 11:30 is at least as good")
net/trade H1130 ≥ ALL in 2010-19, 2020-26 and 2025-26, AND H1130 net > 0 in 2025-26, AND ES H1130 ≥ ES ALL.
FAIL = holding past 11:30 is part of the edge; the founder should leave the bracket working (stop + target are exchange
orders, so being away does not require being flat).
