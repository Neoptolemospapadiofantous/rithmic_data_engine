# VWAP ± 3 SD and ± 2.5 SD + absorption, then the confirmation candle (pre-registered 2026-12-15, before any run)

Founder 2026-12-15, after `band_absorption` (± 2 / 1.5 SD, FAIL 0 of 16): "3SD?".
Everything exactly as research/preregistered/2026-12-15_band_absorption.md — same ticks, bands, anchors (RTH, ETH), touch window, confirmation
candle, absorption zone and ratios (1.5, 2.0; ≥ 100 contracts), stop, targets (1 R, 2 R), cost, periods and references — with the band at
VWAP ± 3.0 SD and ± 2.5 SD.
On record: the plain 3 SD fade on 1-minute bars, 2026-12-14 (`vwap_sd_23`), FAIL.

## Cells: 2 anchors × 2 bands × 2 ratios × 2 targets = 16 judged
PASS (unchanged): ≥ 20 trades in each period; mean R > 0 in A, B and C; pooled t ≥ 3.0; mean R above the ALL group's in each period.
Fewer touches are expected out here; a cell short of 20 trades in a period fails on count and is read as "too few", not as a loss.
Program research/programs/band_absorption_3sd.py → out/band_absorption_3sd.txt. One run.
