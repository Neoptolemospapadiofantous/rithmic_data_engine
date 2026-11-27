# 2026-11-06 — Gap-side wick flags: battery 4 — second chance and concurrent charts (written before the run)

Founder: "more". The two ideas left from the list that need more than one position / attempt per flag. Base = arm D (gap side, measured
move, $130 sizing, stop once green), NQ 2010-07 → 2026-11-05, wick_flag_replay.cpp; net R at today's cost; R per SESSION (all
sessions, no-trade = 0) is the decisive unit because both ideas add trades.
X1 SECOND CHANCE (replay option SECOND=1): after a stop-out, a buy (sell) stop at the same entry price with the same stop and target,
   valid for 2 chart bars, cancelled if the stop price trades first; once per flag; the strategy is otherwise unchanged.
X2 EVERY CHART'S FLAGS: each chart (1, 2, 3, 4, 5 m) replayed as its own instance (wf_tfs = one chart), all five summed — flags on
   different charts can be held at the same time — vs the base (all charts, one position at a time).
PASS (each): R per session higher than the base in BOTH 2019-22 and 2023-26, paired session bootstrap p ≤ 0.025; for X2 also reported:
the worst day (sum of R) vs the base's — concurrent positions raise the day's risk, which a prop account pays for.

## Results
(appended after the run)
Run 2026-11-06 (replay option SECOND=1 added — default output unchanged byte for byte; out/flag_battery4/; flag_battery4.py →
out/flag_battery4.txt).
- **X1 second chance FAIL**: 143 re-entries (+0.00 / +0.44 / +0.69 R each, 2010-18 / 2019-22 / 2023-26) but per session −0.010 / +0.002 /
  +0.000 vs the base (p 0.47) — the re-entries take the place of the next flags (one position at a time); worst day −4.3 vs −3.5 R.
- **X2 every chart's flags PASSES the registered rule** (+0.11 / +0.13 / +0.15 R per session, p 0.002; 2,528 trades vs 1,452) — but
  it is mostly MORE SIZE: 2019-26 per session mean +0.294 vs +0.154 R, sd 3.57 vs 1.96, worst day −8.3 vs −3.5 R, max drawdown 53.7 vs
  32.8 R. Mean ÷ sd 0.082 vs 0.079 — about the same return per unit of risk (≈ +4 %). At the same daily risk (each chart at ~½ size) it
  is ≈ the base; at full size it needs a drawdown budget ~1.6-2.4 × larger. Not a free improvement; a candidate only where the account's
  drawdown room is large relative to the per-flag risk, and only as a paper variant first.
