# Second edge on the days the 10:00 pair skips (2026-11-01, fixed before the run)

Founder: "find a second edge that trades other days". The 10:00 path × direction pair trades only straight-path mornings (~22 % of
sessions). Universe here: mornings that were NOT straight at 10:00 (|10:00 price − 09:30 open| / 09:30-10:00 range < 0.55) — never a
pair day. Four families, specs in research/ideas/ce_*.json, all NQ 1m, cut at 2024-12-31 (2025-01 → today sealed), confirm on ES,
stop 0.25 ATR unless stated, flat 15:55, one trade a day, edge_lab walk-forward + 400-seed controls:

1. ce_late_trend — at 11:00 / 12:00 / 13:00, a straight move since 10:00 (efficiency ≥ 0.55 / 0.7) → follow; 1R or hold.
2. ce_vwap_side — at 11:00 / 12:00 / 13:00, price ≥ 0.5 / 1.0 SD from VWAP → follow the side; 1R or hold.
3. ce_band_fade — 10:30-14:00 on 5m, price ≥ 1.5 / 2.0 SD from VWAP → fade; 1R or 0.5R.
4. ce_gap_fill — at 10:00, a gap ≥ 0.2 / 0.4 ATR still unfilled → trade toward yesterday's close; 1R or 2R.

Judged by the readiness standard v1 (docs/readiness_standard.md) at the live 3.5-pt cost. A family counts only if it is
RESEARCH-READY with a sealed holdout PASS and its daily P&L correlation with the pair is low. 22 variants in all — the R9 t ≥ 3 bar
covers the multiple testing. Nothing is tuned after the run; a fix is a new idea id.

## Results (appended after the run, out/second_edge_readiness.md)

All four FAIL. ce_late_trend walk-forward PF 1.11, t 1.0, live-cost PF 0.87, controls dir 93 % / random time 0 % (the timing adds
nothing). ce_vwap_side PF 1.01, t 0.1, live-cost 0.78. ce_band_fade PF 0.77, t −3.2 — fading the bands LOSES significantly even on
choppy mornings (the market keeps going). ce_gap_fill PF 1.01, t 0.2, live-cost 0.83. No second edge on non-pair days from these.
