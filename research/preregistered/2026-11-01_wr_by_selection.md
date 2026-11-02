# 2026-11-01 — Win rate by SELECTION rather than by shape (founder: "find more WR strategies")
Written before the run. Shapes above ~65 % win failed (2026-11-01_high_wr). Here the other lever: take only the best-context signals of
the proven entries and report the win rate of each subset, by target. Subsets known at entry: conviction score 4; score ≥ 3; score 4 AND
VIX fell ≥ 3 %; VIX ≥ 20; VIX fell ≥ 3 %; take/skip model says take (gap retest only). Entries: gap retest (2R / 1R / 0.75R / 0.5R),
10:00 momentum (2R / 1R / 0.5R), ORB15 gap (3R / 1R / 0.75R). Report win %, PF, pts/trade, trades/yr for 2011-24 and 2025-26.
A subset is USEFUL if win ≥ 60 %, PF ≥ 1.3 in both periods and ≥ 15 trades/yr. Description + holdout, no new fitting (the subsets
were defined by earlier pre-registered tests).

## Results (out/wr_by_selection.txt) — USEFUL subsets (win ≥ 60 %, PF ≥ 1.3 in BOTH periods, ≥ 15 trades/yr)
gap retest 0.5R · score 4: 74 % PF 1.53 +7.0 (20/yr) → 2025-26 77 % PF 1.45 +12.6 (27/yr)
gap retest 0.75R · score 4: 64 % PF 1.36 +6.5 (21/yr) → 65 % PF 1.34 +13.5 (27/yr); · VIX fell: 65 % PF 1.54 +9.5 → 62 % PF 1.36 +15.2
10:00 momentum 1R · score ≥ 3: 62 % PF 1.59 +7.4 (19/yr) → 70 % PF 2.43 +30.4 (28/yr)
ORB15 gap 0.75R (2× stop) · score 4: 63 % PF 1.43 +10.7 (21/yr) → 60 % PF 1.35 +16.8 (25/yr)
Near: 10:00 mom 0.5R score 4 (71 % → 75 %, PF 1.69 → 1.79, 11-13/yr); take/skip on gap retest 0.75R (65 % → 59 %, PF 1.17 in 2025-26).
Selection raises win rate 5-8 points at the same target with HIGHER PF (the opposite of the shape lever) at the cost of ~¼ the trades.
