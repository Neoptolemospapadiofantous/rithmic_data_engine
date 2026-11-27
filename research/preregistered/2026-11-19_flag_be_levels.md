# Breakeven / profit-lock stop on the 1-minute flags (pre-registered 2026-11-19)

Founder: "lets do 1-minute flags trail or be". Trails on the current rule are closed (2026-11-09 flag_volume_rtrail: 16 cells,
best ≈ 0 against +0.37 / +0.43 R). Breakeven was only tested on the older arm D (2026-11-05: +0.17 R against +0.29 R).
This run: breakeven and profit-lock levels on the CURRENT rule (arm F, wick stop, target 2× the pole, ≤ 2 a day).

- Input: the replay's own trade list on the hole-filled cache (3,178 flags, 2010-07 → 2026-11-05), re-simulated on 1-minute
  bars. Base re-simulation must reproduce the replay (measured before the run: exit reason 100.0 %, points 99.3 %).
- Cells: breakeven (stop to the entry) once price has gone +1 / +2 / +3 / +5 R; lock +1 R at +3 R; lock +2 R at +5 R.
  The level is armed on a bar's extreme and acts from the NEXT bar. A moved stop pays 0.5 pt slippage. $5 a contract.
- Pass: R per flag ≥ the base in ALL of 2010-19, 2020-24, 2025-26. Win rate, scratches and the losing run are reported.
- No trail cells. No further breakeven cells after this run.
