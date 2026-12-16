# VWAP band + absorption + confirmation candle in Asia, London and the whole Globex night (pre-registered 2026-12-15, before any run)

Founder 2026-12-15, after the NY-morning runs (`band_absorption` ± 2 / 1.5 SD and `band_absorption_3sd` ± 3 / 2.5 SD, both FAIL 0 of 16):
"check again on london asia and globex".

## Data
Ticks: NQ.c.0 trades with aggressor side for all hours, extracted today from the owned MBO files with `build-exp/dbn_tool ticks` to
`/media/theone/381C48C51C48803C/databento_20261110/all_ticks/` (2023-03 → 2026-03). Bands from `edge_lab_live/cache/NQ.csv` 1-minute
bars: VWAP anchored at 18:00 ET (the session's own VWAP) and its volume-weighted SD, through the PREVIOUS minute.
A night = 18:00 ET → 09:25 ET; kept when it has ≥ 5,000 prints, starts by 18:30 and reaches 09:00 (the month files cut each month-end night in two — those are dropped).

## Rule — exactly `2026-12-15_band_absorption.md` (touch, battle, confirmation candle within 5 bars, absorption within 2.00 points of the
extreme, entry at the first print after the confirmation bar, stop one tick beyond the extreme, target 1 R or 2 R, cost 0.25 pt, at most
3 trades per side per window per night), with three changes fixed here:
- Windows (ET): ASIA touches 19:00–01:30, flat 02:00 · LONDON touches 03:00–07:30, flat 08:00 · GLOBEX touches 18:30–08:45, flat 09:25.
  GLOBEX contains the other two; it is not an independent sample.
- Bands: VWAP ± 1.5, 2.0, 2.5, 3.0 SD.
- Absorption volume floor: ≥ 20 contracts on the absorbed side (was 100 in New York hours; night volume is far lower). Ratios 1.5 and 2.0.

## Cells: 3 windows × 4 bands × 2 ratios × 2 targets = 48 judged (long + short pooled; sides shown apart)
Periods A 2023-03 → 2024-03, B 2024-04 → 2025-03, C 2025-04 → 2026-03.
PASS: ≥ 20 trades in each period; mean R > 0 in A, B and C; pooled t ≥ 3.3; mean R above the ALL group's (same window, band, target) in
each period. References: ALL confirmed touches and NOT ABSORBED.
Program verdict: PASS when at least one cell passes. A pass is a candidate for a forward record, never a rule change.
Limits to state: 37 months; my numbers for what he does by eye; night stops of a few points make the one-tick stop and the 0.25 cost large in R.

Program research/programs/band_absorption_night.py → out/band_absorption_night.txt. One run.
