# Entries at gamma strikes (pre-registered 2026-12-14, before any run of the program)

Founder 2026-12-14, on the flashdashtrades reel ("02 · Location: the value area highs and lows, plus gamma exposure strikes like the king
node, are your entry spots"): "test entries at the gamma strikes".

## Data limit, stated up front
The only strike-by-strike options history on disk is `databento_20261110/opt_daily` (the NQ.OPT parent: per option the last open interest
and settlement, 2010-06 → 2026-11-10). From 2016 that is the QUARTERLY NQ options only — no weekly, daily or month-end expiries, no QQQ,
NDX or SPX options. The reel's "king node" is drawn from all expiries incl. 0DTE. So this tests gamma strikes of the quarterly NQ options;
a fail here does not close the weekly / 0DTE version (forward record only, data/regime_forward, from 2026-11).
On record: dealer gamma NET as a day regime on the plan trades (2026-11-28) FAIL 0 of 12. Not on record: strikes as price levels.

## Levels, known at 09:00 of session D
Option set and gamma per option exactly as `dealer_gamma_trades.py` (front quarterly future, Black-76 implied volatility from the
settlement, F = the prior session's close). Per strike: CG = Σ call gamma × OI, PG = Σ put gamma × OI. Only strikes within 2.5 × ATR14 of F.
- KING = the strike with the largest CG + PG.
- CALL WALL = the strike at or above F with the largest CG. PUT WALL = the strike at or below F with the largest PG.
- PLACEBO = among strikes in the band whose CG + PG is in the bottom half and that are none of the three above, the one nearest to F.
  (Same grid of round strikes, little gamma: separates "gamma" from "round number".)

## Trade (1-minute bars, `edge_lab_live/cache/NQ.csv`, 09:30 → 15:00 for entries, flat 15:55)
First touch of the level in the session by a bar whose previous close was on the other side by at least 0.05 ATR14. Approach from above →
LONG at the level, from below → SHORT at the level (a resting limit; filled when the bar trades through the level by one tick).
Stop 0.20 ATR14 beyond the level, target 0.40 ATR14; both in one bar = stop. R = (points − 0.25) / stop distance. One trade per level per day.
Bias (the reel's "direction"): B2 of `2026-12-14_value_bias_calm_vol` — overnight value midpoint above / below yesterday's.

## Cells
- E1 KING, every touch. E2 KING, only touches whose side = the bias (the reel's rule: bias + location).
- E3 the walls: SHORT at the call wall touched from below, LONG at the put wall touched from above.
- P0 the placebo strike, every touch (reference, not judged).

## Verdict per cell — PASS needs all, else FAIL (3 judged cells)
1. ≥ 60 trades in P1 (2011-18) and in P2 (2019-24), ≥ 15 in P3 (2025 → 2026-11).
2. Mean R > 0 in P1, P2 and P3.
3. P1 + P2 pooled: t ≥ 2.6 (one-sided 0.05 after × 3 … about 0.005 per cell).
4. Mean R above the placebo strike's in P1 and in P2.
Program verdict: PASS when at least one cell passes. A pass is a candidate for a forward record, never a rule change.

Program research/programs/gamma_strike_entries.py → out/gamma_strike_entries.txt. One run.
