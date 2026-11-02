# 2026-10-31 — ORB 5 and ORB 15 with every feature found so far (founder: "orb test 5m and 15m with all features so far")
Written before the run. Base = research/ideas/orb5.json / orb15.json (first 1-min close beyond the 5/15-min opening range,
09:35/09:45 → 11:30, flat 15:55) with a SMALLER grid to keep the luck bar low: srng {0 = 0.25-ATR stop, 1 = other side of the range},
width w {0.5, 9 (any)}, target rr {2, 3} = 8 variants. Each feature is added as a filter (and its complement as a control), the rest
unchanged. d = the break direction.
| id suffix | feature (why it might matter, from earlier work) | filter |
|---|---|---|
| _gap | gap side (the gap retest / cascade family) | !rollwin && abs(gap) >= 0.1 && sign(gap) == d |
| _path | straight morning (10:00 path rule) | abs(px - open) / max(hod - lod, 1) >= 0.55 |
| _vwap | on the VWAP side of the trade | d * (px - vwap) > 0 |
| _flow | RTH aggressor delta agrees (2023-03+ only; elsewhere no trade) | d * cdelta > 0 |
| _rvol | heavy volume (RVOL ≥ 1.2) | rvol >= 1.2 |
| _vix | fear (VIX ≥ 20) | vix >= 20 |
| _all | at least 3 of gap / path / vwap / rvol agree | (gap) + (path) + (vwap) + (rvol) >= 3 |
Each also as `_not` (the complement). Range 2010-07 → 2024-12 (edge_lab gates), then once on 2025-01 → 2026-10 (holdout).
**PASS** = the full edge_lab verdict (screen, walk-forward, controls, robustness, prop fit) AND beats its own complement per trade
AND holdout 2025-26 net > 0. 2 ORBs × 7 features = 14 tests (+ complements, + 2 bases): best-of-14 → a lone PASS among failing
neighbours is a candidate only.

## Results (2026-10-31; edge_lab reports orbx*; holdout = the same specs re-run to 2026-10-16, 2025-26 months summed)
| test | 2010-24 verdict, pts/trade | complement | 2025-26 (≈ trades, pts/trade) | rule |
|---|---|---|---|---|
| ORB 5 base / ORB 15 base | FAIL WF +1.09 / FAIL controls +2.20 | — | +9.2 / +9.3 (~300 each) | — |
| ORB 5 + gap side | PASS +6.49 (PF 1.31) | −2.54 | ~145, +1.2 | PASS (weak recent) |
| **ORB 15 + gap side** | **PASS +6.84 (PF 1.33)** | −1.90 | ~119, **+12.3** | **PASS** |
| ORB 5 + 3-of-4 (gap/path/vwap/rvol) | PASS +3.88 | −1.54 | ~168, +6.6 | PASS |
| **ORB 15 + 3-of-4** | **PASS +4.46 (PF 1.22)** | +0.91 | ~152, **+22.7** | **PASS** |
| ORB 5/15 against VWAP (vwap_not) | PASS +6.12 / +7.94 | base | −0.7 / +1.6 (~34) | fail / technical pass — the VWAP filter is almost always true on a break, so this is a small odd subset; not trusted |
| path, flow (2023+), rvol, VIX (each, both ORBs) | all FAIL (controls / walk-forward) | | | fail |
Reading: the only feature that turns ORB into an edge is the GAP SIDE — the same opening/gap-direction family as the gap retest.
