# 2026-11-01 — Conviction sizing on the gap trades (gap retest, ORB 15 gap side)
Written before the run. Score at the entry, 0–4, from signals found era-robust on 2026-10-13 (prop_account_math): (1) gap in the trade
direction (always true here — counted anyway so the scale matches), (2) overnight move 18:00 → 09:30 in the trade direction, (3) the 09:50
one-minute close in the top (long) / bottom (short) quarter of the 09:30–09:50 range, (4) |09:50 close − 09:30 open| ≥ 0.35 × that range.
Walk-forward trades 2011-26 (readiness / rank wf_trades, net pts at that day's price → today's ATR). Report R per trade by score and
period, then two sizing rules vs flat 1 unit: A) skip score ≤ 1, 1 unit at 2-3, 2 units at 4; B) size = score/2 units (0.5 … 2).
Control: the same rules applied to randomly shuffled scores (500 seeds) — a rule ADOPTED only if its pts/day beats ≥ 95 % of shuffles
in 2011-24 AND its 2025-26 pts/day ≥ flat's.

## Results (out/conviction_sizing.txt) — ADOPT rule A (and B) on both gap strategies
R per trade by score, 2011-24: gap retest 1: −0.12 (42) · 2: +0.05 (569) · 3: +0.19 (213) · 4: +0.25 (389); ORB15 gap −0.04 / −0.01 / +0.15 / +0.34.
2025-26: score 4 +0.18 / +0.15 (48 / 49 trades), score 2 ≈ 0 / −0.09, score 3 negative on ~20 trades.
Rule A (skip ≤ 1, 1 unit at 2-3, 2 units at 4): gap retest +22.8 vs flat +14.1 pts per traded day 2011-24, beats shuffled scores 100 %,
2025-26 +7.6 vs +3.5; ORB15 gap +20.3 vs +10.9, 100 %, 2025-26 +9.6 vs +6.7. Rule B (size = score/2) similar. Worst day unchanged (one
score-4 loss at 2 units ≈ a flat 2R day). Note: half of the gain is the 2× size on score-4 days (more risk, same edge); the skip part
removes ~3 % of trades. The STRONGER reading: score-2 trades (≈ 45 % of all) earn ≈ 0 — the edge lives in scores 3-4.
