# Tick-bar flag grid (2026-11-08)

Founder: "so lets grid the tick" — after preregistered/2026-11-08_flag_1m_tick.md Part 2 (NY 1000-tick flags +0.10R t 1.5, beat an
other-day control by +0.26R t 3.1, not passed). Constraints kept: 1-2 trades a day, 3-hour registration windows.

## Grid (flag_tick_grid.cpp, one pass over the MBO months; every cell trades one position at a time)
- bar size N prints: 300, 500, 750, 1000, 1500, 2000, 3000
- pole ≥ k × session average bar range: k = 3, 4, 5, 6
- pullback band: 15-50 % or 15-35 % of the pole
- session-trend filter: strict (close > open & VWAP & ≥ 55 % up the session range) · loose (close > open & VWAP) · none
- target: measured move · 1R · 1.5R · 2R
= 672 cells × 3 sessions (NY 09:45-12:45, LONDON 03:00-06:00, ASIA 20:00-23:00 ET). Entry/stop/fills as in the Part 2 rules,
12-bar order life, flat 15:55 / 09:25, real fills, 0.20-pt commission.

## Selection (no peeking)
TRAIN = 2023-03-01 → 2024-09-30, TEST = 2024-10-01 → 2026-03-18. Per session, the cell with the best TRAIN mean R among cells with
≥ 0.5 trades a day in TRAIN (≥ 150 trades) is chosen; also the top 10 TRAIN cells as a group. Reported on TEST only: mean R, t,
trades/day, first-2-a-day version, and the other-day same-clock control (flag1m_tick mode 1). Grid health: share of all cells with
TEST R > 0, and the rank correlation of TRAIN vs TEST R across cells (≈ 0 means the grid is fitting noise).

## Pass
Chosen cell: TEST mean R > 0 with t ≥ 2, beats its control on TEST, ≥ 0.5 trades a day. Anything else = paper candidate at most.
Nothing goes live without the founder.

## Extension (founder "sure do both", same day): bar sizes 3000 / 4000 / 5000 / 6000 / 8000 prints
Same 4 × 2 × 3 × 4 other dimensions (480 cells), same TRAIN/TEST and pass rule. CAVEAT stated before running: this range was chosen
AFTER seeing that N3000 led on TEST, so the extension's TEST is not clean — it can only say where the edge stops growing. The
clean judge is the forward paper run (tick_flag_paper, collector ticks from 2026-09-18 on, which no grid has seen).

## Extension 2 (founder: "can we do the full ticks to 5m as we have in the charts?"): TIME bars 1 / 2 / 3 / 5 minutes
Bars built from the same prints on clock buckets (a bar closes at the first print of the next bucket, as on the chart); detection on
the bar, entry / stop / target / fills on the prints, same 4 × 2 × 3 × 4 dimensions (384 cells), same TRAIN/TEST and pass rule.
Read together with the tick-bar grids as one ladder: 300 ticks → 8000 ticks and 1m → 5m.
