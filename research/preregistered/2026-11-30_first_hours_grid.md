# What the first hours say about the rest of the day — a grid (2026-11-30)

Founder 2026-11-30: "which of the days that went up first hours stayed there which reverted etc do a grid test".
A measurement, not a trade test: no cell is traded here and there is no pass bar. A cell is only MARKED when it is far from a coin flip
in both periods; a marked cell is a question for a pre-registered trade test, not a result.

Program research/programs/first_hours_grid.py → out/first_hours_grid.txt. NQ 1-minute bars 2010-07 → 2026-11-27, NY session, days with
≥ 300 bars. ATR = mean high−low of the prior 14 NY sessions.
- Window W = the first 30 / 60 / 90 / 120 minutes from 09:30. Move = (price at the end of W − 09:30 open) ÷ ATR.
- Classes: strong up ≥ +0.30 · up +0.10 … +0.30 · flat −0.10 … +0.10 · down −0.30 … −0.10 · strong down ≤ −0.30.
- From the end of W to 15:55, measured in the direction of the first move (flat: upward):
  CONT % = closes further that way than at the end of W · MORE = mean further move in ATR · BACK % = trades back to the 09:30 open ·
  HELD % = still on the first move's side of the open at 15:55 · NEWX % = trades beyond the window's extreme (flat: either side).
- Second table, W = 60 and 120, directional classes: split by straight (|move| ≥ half the window's range) / choppy, and by with / against the gap.
- Periods P1 2010-07 → 2019-12, P2 2020-01 → 2026-11.
MARKED: CONT % at least 2 standard errors from 50 % in the same direction in P1 and P2, with ≥ 100 days in each.
