# 2026-10-31 — Daily VWAP direction as a filter on the live set (founder: "daily vwap direction like we had?")
Written before the run. The VWAP book's trend gate G0: the session VWAP's slope over the last 30 minutes (vwap now − vwap 30 min
earlier, both RTH-anchored) in the trade's direction by ≥ 0.2 × the VWAP SD (`vsd`). Added as a filter (and its complement) to the four
live strategies' edge_lab specs, nothing else changed: gap_or_retest, pdm_mom, pdm_gap, orbx15_gap → ids vwd_<base> / vwd_<base>_not.
Range 2010-07 → 2024-12 (gates), then 2025-01 → 2026-10 once.
**ADOPT** = edge_lab PASS, better per trade than the unfiltered base AND than its complement, and 2025-26 per trade ≥ the base's.
4 tests → a lone pass is a candidate.

## Results (2026-10-31)
2011-24 / 2025-26 pts per trade, base · VWAP agrees · VWAP against: gap retest +9.0/+6.5 · +8.4/+11.2 · +3.7/+3.1; ORB15 gap +6.8/+12.3 ·
+6.3/+14.3 · +7.2/−2.8; 10:00 gap +11.6/+7.3 · +11.0/+15.4 · +0.3/+0.0; 10:00 momentum +8.8/+46.2 · +6.7/+51.6 · (27 / 3 trades).
ADOPT: none (no filtered version beats its base per trade in 2010-24). Pattern: for gap retest and 10:00 gap the AGAINST trades earn
≈ 0 in both periods → "skip when VWAP slopes against" is a forward-paper candidate for those two only.
Same day, same four strategies: edge_lab `exits` — only gap retest passes (exit on a 5-min close back through the 09:30 open, +9.80 vs
+8.78); `meta` take/skip — gap retest PASS all gates (2015-26 OOS: 788 of 1,131 taken, +17.51 vs +10.47 pts/trade, PF 1.65 vs 1.38,
better in 3/3 eras, 2025 +1,240 vs +648; leans on vixc1, ES move, move size, prior IBS, pullback); ORB15 gap and 10:00 gap FAIL random
skip, 10:00 momentum FAIL improves.
