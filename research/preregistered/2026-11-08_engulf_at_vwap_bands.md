# 2026-11-08 — Engulfing candle after price tags session VWAP / ± 1 SD / ± 2 SD, traded as the reversal off the level (written before the run)

Founder: "test engulfing at VWAP and the SD bands" (same day as 2026-11-08_engulf_at_key_area.md — all 12 cells FAIL there). Already dead:
`pc_engulf_lvl` (VWAP among its levels, NY, WITH the trend, FAIL screen); VWAP ± 2-3 SD touch fades (2026-11-03, negative after cost);
the level map (VWAP / ± 1 / ± 2 SD bounce rate 50 %). NEW: the engulfing confirmation at the bands, the reversal, all three sessions.
Program research/programs/engulf_key_area.py with LEVELS=VWAP (same rule, stop, cost, sessions, bar as the key-area file).

## Levels (dynamic, known before the bar)
Session VWAP and SD (1m typical price × volume, anchored at the session start: NY 09:30, LONDON 02:00, ASIA 18:00), read at the close
of the PREVIOUS 5m bar; no signal in the first 15 minutes. B0 = VWAP (support from above and resistance from below), B1 = VWAP ± 1 SD,
B2 = VWAP ± 2 SD (each band can be tested from either side; the trade is always the reversal away from the band, back the way price came).
"Came from" = the 5m close 30 min earlier on the other side by ≥ 0.10 ATR, as in the key-area rule.

## Cells, control, bar
{B0, B1, B2} × {1.5R, 2R} = 6 cells per session → Bonferroni p ≤ 0.0083 within a session. Fake-level control: every level shifted by
± 0.5 SD (same day, same code). Bar unchanged: eras all > 0, t ≥ 3, PF ≥ 1.2, ≥ 20 trades/year, control p ≤ 0.0083, ES 2019-26 > 0.

## Results
(appended after the run)

### Run 2026-11-08 (engulf_key_area.py LEVELS=VWAP SESS=RTH|LONDON|ASIA → research/programs/out/engulf_vwap_{rth,london,asia}.txt). **All 18 cells FAIL.**
NQ net R/trade, 1.5R / 2R: NY VWAP −0.31 / −0.30, ±1 SD −0.25 / −0.26, ±2 SD −0.23 / −0.24 (117-260/yr) · LONDON VWAP −0.45 / −0.43,
±1 SD −0.38 / −0.40, ±2 SD −0.41 / −0.42 · ASIA VWAP −0.36 / −0.36, ±1 SD −0.42 / −0.44, ±2 SD −0.40 / −0.39. Win 33-41 % = the target's
break-even rate (≈ 0 before cost). No era is positive except ASIA VWAP / ±2 SD 2023-26 (+0.02 … +0.04). ES negative everywhere.
Fake-level control: LONDON ±1 SD real beats shifted bands (+0.06 R per session, p < 0.001) — but both lose (−0.38 vs −0.41 R/trade);
everywhere else real ≈ or worse than shifted (±2 SD worse in all three sessions). Not adopted.
