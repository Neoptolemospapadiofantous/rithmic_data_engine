# 2026-11-03 — deep order-book features as a take/skip filter on signals that already pass (queue item 5)
Written BEFORE any outcome was looked at (only the schema, non-zero counts and the timestamp alignment were inspected).

## Data, and what is actually in it (checked before choosing features)
- `bot/data/parquet/mbo_features_1m.parquet` (1,056,414 rows, 2023-02-26 → 2026-03-18). **Only the book-SNAPSHOT columns are
  populated** (`bk_*` imbalance/depth/HHI/slope/wavg-dist/resilience at L1/L3/L5/L10, microprice, their z60/z300/roc/acc
  transforms, `ms_depth_renewal`). **Every trade-flow (`tf_*`), order-dynamics (`od_*`: add/cancel rates, cancel-to-trade,
  fleeting ratio, queue turnover) and other `ms_*` column is 0 in all 1,056,414 rows** — never computed. So cancel-to-trade and
  fleeting ratio cannot be tested from this file.
- `lob_features_1m.parquet` (260,100 rows, 2023-02-26 → 2026-02-27, RTH-ish): has `cancel_ratio_30s` (75 % non-zero) — used as
  the only available cancel measure.
- `tick_features_1m.parquet` (2023-03-01 → 2026-03-05): aggressor `volume_imbalance` per minute.
- **Timestamps (verified):** all three parquet files carry REAL UTC (`datetime64[ns, UTC]`). Converted to America/New_York wall
  clock, the parquet label L matches the edge_lab cache label L exactly: `bk_mid` at L vs NQ.csv close of bar L, 09:35-15:00,
  241k minutes: median |diff| 0.25 pt (75 % ≤ 0.5) at shift 0 vs 4.1 pt at ±1 min; reading the UTC epoch as if it were ET wall
  clock gives a 63.5-pt median miss. tick_features' trade-count spike sits on the 09:30 ET label (bar-start labels, like NQ.csv).
  So row L = state at the END of minute L. edge_lab fills at open[e] (`entry_epoch` = bar e start, ET wall) → the feature row
  used is **L = entry_epoch − 60** (the book as of the instant of entry; nothing later).

## Signals (edge_lab walk-forward trades; only 2023-03-01 → 2026-03-18 overlaps)
Families: (A) gap_or_retest `data/readiness/all/reports/gap_or_retest__full.wf_trades.csv` (+ hw_gap_or_retest_rr075_s1 reported
alongside, same family, not counted twice); (B) so_cascade `data/readiness/reports/so_cascade__full.wf_trades.csv`;
(C) the 10:00 pair pdm_mom + pdm_gap (scratchpad full/reports, pooled; same-day duplicates kept — they are separate trades).
Masked: 2026-03-04 and 2026-03-05 (known bad buy-volume days). Trades with no feature row at L are dropped (counted).
Outcome: R = net_pts / stop_pts.

## Features (8, fixed now; "signed" = multiplied by trade dir so + means the book leans WITH the trade)
1. `imb5`   = dir × bk_imbal_l5
2. `imb10`  = dir × bk_imbal_l10
3. `micro`  = dir × bk_microprice_dev
4. `res5`   = dir × (bk_resilience_bid_l5 − bk_resilience_ask_l5)/(sum)  (replenishment on the trade's support side)
5. `slope10`= dir × (bk_slope_bid_l10 − bk_slope_ask_l10)/(sum)
6. `depthz` = z60_bk_depth_total_l5 (unsigned: thin vs thick book vs last hour)
7. `cancel`  = lob cancel_ratio_30s (unsigned)
8. `flow`    = dir × tick volume_imbalance (aggressor flow in the minute before entry)

## Method
Calendar quarters. Walk-forward, expanding: test quarters start once ≥ 4 earlier quarters exist (≈ 2024Q2 → 2026Q1). On the past
quarters only: threshold = median of the feature; side = the half (≥ / <) with the higher mean R. Test quarter: take = on that side.
Pool all out-of-sample test trades: report take vs skip n, mean R, win rate, PF, trades kept/yr. Statistic = mean R(take) − mean
R(skip). Permutation control: shuffle the feature across trades WITHIN each quarter, re-run the whole walk-forward, 400 draws,
p = share of draws ≥ observed.
**Bar (per feature):** stat > 0 with p < 0.05 in ≥ 2 of the 3 families, and the same sign (positive) in those families.
Secondary (descriptive): does any feature lift the 10:00 pair's OOS take-group PF toward 2.5 while keeping ≥ ~15 trades/yr?
**Power warning:** ~3 years, test window ~2 years; family A has ~100-150 OOS trades, the 10:00 pair fewer. 8 features × 3 families
= 24 tests → ~1.2 false p < 0.05 expected by chance; the 2-of-3 rule is the guard. Weak power: a null result does not prove no effect.
Program: `research/programs/deepbook_takeskip.py`, output `research/programs/out/deepbook_takeskip.txt`.

## Results (run 2026-11-03, `research/programs/out/deepbook_takeskip.txt`, 5 s, 1.2 GB)
**FAIL — 0 of 8 features pass in any family (no p < 0.05 anywhere, 0/24 tests).** Walk-forward OOS 2024Q2 → 2026Q1:
| feature | A gap_or_retest diff R / p | B so_cascade | C 10:00 pair |
|---|---|---|---|
| imb5 | −0.114 / 0.78 | +0.009 / 0.49 | −0.396 / 0.98 |
| imb10 | +0.266 / 0.065 | +0.136 / 0.18 | −0.217 / 0.85 |
| micro | −0.024 / 0.60 | −0.083 / 0.71 | −0.121 / 0.77 |
| res5 | −0.115 / 0.71 | +0.031 / 0.41 | −0.072 / 0.64 |
| slope10 | +0.206 / 0.115 | +0.017 / 0.48 | −0.364 / 0.97 |
| depthz | +0.099 / 0.26 | −0.265 / 0.96 | −0.083 / 0.66 |
| cancel | −0.152 / 0.67 | +0.127 / 0.22 | −0.104 / 0.63 |
| flow | −0.260 / 0.94 | +0.025 / 0.40 | −0.147 / 0.72 |
- Closest: L10 imbalance with the trade on gap_or_retest (take PF 1.69 vs skip 1.07, p 0.065) and so_cascade (+0.136, p 0.18) —
  but it reverses on the 10:00 pair (−0.217) and fails on the hw_rr075 variant of the same family (+0.029, p 0.40). Not a finding.
- 10:00 pair (213 trades, OOS 163, all PF 1.78): NO feature's walk-forward take group raises PF — best take PF 1.72 (res5).
  The skip groups of imb5 (PF 2.40) and slope10 (PF 2.50) look good only because walk-forward picked the WRONG side; choosing
  the other side now would be hindsight on 2 years — not usable.
- Data finding worth more than the test: the mbo parquet's order-dynamics/trade-flow columns (cancel-to-trade, fleeting ratio,
  add/cancel rates, queue turnover, VPIN, spoofing…) are all-zero for the whole file — only book snapshots were ever computed.
- Power: ~150-370 OOS trades per family over 2 years; an effect of ~0.1 R would need several times this. Null ≠ proven absent,
  but no lead to pursue.
