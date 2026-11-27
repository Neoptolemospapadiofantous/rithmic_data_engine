# Cascade: no target (hold to 15:55) vs the live 3R target (2026-11-10, founder: "test")

Origin: quant_r3_exits.py T4 side note — with no target the cascade beat 3R in 2015-19 (52 vs 38 $/trade) and 2020-26 (230 vs 219).
Seen in hindsight over all years: the 2025-26 holdout is SEEN; only forward trades are clean.
Specs (research/programs/specs_20261110_cascade_hold/): grid_cascade logic with the live parameters fixed (k1 0.2, k2 0.35, be 0, partial 0):
  casc_rr3_s25 (live) vs casc_rr0_s25 (no target); neighbours casc_rr3/rr0_s20 and _s35 (stop 0.20 / 0.35 ATR).
PASS (all): casc_rr0_s25 passes edge_lab's gates; its walk-forward net/trade AND $/yr beat casc_rr3_s25 in 2010-19 AND 2020-26;
max drawdown no worse than 1.25× the live one; rr0 beats rr3 at BOTH neighbour stops. Then: a paper id, no live change without the founder.

## Result (2026-11-09 evening ET; reports in research/programs/specs_20261110_cascade_hold/out/reports/) — FAIL, keep 3R
Walk-forward at 0.25 pt: live stop 0.25 ATR — 3R 8.68 pts/trade, $3,582/yr (2010-19), $38,655/yr (2020-26), DD $23.0k, Sharpe 1.79;
no target 8.46, $5,862/yr, $34,729/yr, DD $23.7k, Sharpe 1.51. No target wins 2010-19, loses 2020-26 and on Sharpe.
Neighbours: no target ahead at stop 0.20 (8.00 vs 6.93) and 0.35 (8.27 vs 7.32), but 0.25 + 3R is the best cell overall. The T4 side note
came from my bar simulator's raw means; edge_lab's walk-forward does not confirm it.
