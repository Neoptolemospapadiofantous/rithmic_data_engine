# Path-agree gap-side box breakout with a fixed 10 / 20 / 30 / 40 point bracket, on ticks (pre-registered 2026-12-16, before any run)

Founder 2026-12-16, on the chart page of `or30_box_break_path` (full-box bracket, now ~180–300 points): "has to be between 10-40 points".
Read as: the stop and the target must each be 10 to 40 points. (The other reading — a box 10 to 40 points high — no longer exists:
the last such path-agree day was 2023-12-27; on 2010–23 those 309 trades made +0.098 R, 58 % wins, a slice of the result already seen.)

## Why ticks
The box is ~180 points now and a 1-minute bar often spans 20+; a 10-point bracket cannot be ordered inside a bar (2026-12-15 vp_nodes_scalp).

## Test (program or30_box_break_pts.py; NQ trades `databento_20261110/all_ticks/`, 2023-03 → 2026-03)
Per day, from the ticks: box = high / low of 09:30:00–09:59:59; path = (last print before 10:00 − first print from 09:30) ÷ box height,
|path| ≥ 0.55. Gap side = sign(09:30 open − prior RTH close) from the bar cache. Day used when the path's sign = the gap's side.
BREAK: stop order one tick beyond the box edge on that side, filled at the first print at or through it, from 10:00:00 to 11:30:00.
MARKET (control): the first print from 10:00:00, one tick of slippage.
Bracket 1:1, T = 10, 20, 30, 40 points: target fills at its price once a print trades one tick through it; stop fills at the first print
at or through it (that print's price); else flat at the last print before 12:00:00. Cost 0.25 pt ($5). 8 cells (4 judged BREAK cells).

## Verdict
A BREAK cell PASSES when: mean points after cost > 0 in each of 2023-03→24-03, 24-04→25-03, 25-04→26-03 · ≥ 20 trades in each ·
pooled t ≥ 3.0 · above the MARKET mean in each period. VERDICT PASS if any cell passes. A pass is a candidate for a forward record only.
Limits known before the run: about 150 days in 37 months; these years are part of the bar test already seen.
