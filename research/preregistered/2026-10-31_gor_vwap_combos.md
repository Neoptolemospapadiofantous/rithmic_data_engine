# 2026-10-31 — What else goes with the gap retest and the VWAP book (founder: "test all")

Written before any result. Four questions, each with its pass rule.

## Inputs (fixed)
- **GOR** = gap retest, walk-forward trades over all years incl. 2025-26 (`data/readiness/reports/gap_or_retest__full.wf_trades.csv`,
  readiness standard v1: cost 1.5 pts at each day's price). **MON** = `monday_long__full`, **WEAK** = `weak_day_long__full` (same source).
- **VWAP** = the NY VWAP trend book exactly as on paper: `ny_e2e.cpp` candidates (hold exits) → `ny_e2e.py` walk-forward selection,
  `DUMP=150,150,1` (day cap +150 / flatten −150, one position), out-of-sample 2015 → 2026, cost 1.5 at today's ATR.
- Units: everything converted to **today's ATR points** (× 307 / that day's ATR) so years are comparable; cost as in each source.
- Periods: 2015-18 · 2019-22 · 2023-24 · 2025-26.

## T1 — VWAP thesis exit on the gap retest (`scripts/edge_lab.sh exits research/ideas/gap_or_retest.json`)
The edge_lab exits module, unchanged: rules vwap / open / stall / vwap+stall / runners / 15-min trail / flow / mext / liq / orbt.
**Pass** = its own gates (better per trade, beats the path-blind time-exit twin ≥ 99 %, better in ≥ 2 of 3 eras incl. 2023-26,
higher prop break-even fee). On the cascade only `vwap` and `vwap_stall` passed.

## T2 — Developing-POC side as a filter on the VWAP book
`FILTER="r['poc']==1"` (entry on the trade's side of today's developing POC) vs the base and the complement (`poc==-1`).
The walk-forward re-selects cells on the filtered trades (the filter is part of the rule). **Pass** = per session higher than the
base in every period incl. 2025-26, the complement lower than the base, and the filtered book beats ≥ 95 % of 100 random vetoes that
drop the same share of candidate trades (`FILTER="hash" seeded`).

## T3 — Overlap of VWAP and GOR
Days both trade; share in the same direction; correlation of daily P&L; per-trade result of each leg on shared same-direction days
vs its own other days. Description, no pass rule; it decides T4's framing.

## T4 — How to hold them together (and the three-leg book)
Daily P&L, mean, mean/sd, worst day, 95 % max drawdown (block bootstrap, 20-day blocks, 2,000 paths, 1 year), by period, for:
(a) GOR alone · (b) VWAP alone · (c) both as separate positions (opposite directions the same day = the later one skipped —
prop hedging rule) · (d) first signal only (the later one skipped whatever its side) · (e) GOR + MON + WEAK (all separate) ·
(f) (c) + MON + WEAK.
**Preferred** = highest mean/sd over 2015-26 with the latest period (2025-26) positive; ties → lower 95 % drawdown.

## Results (2026-10-31; research/programs/out/gor_vwap_combos.txt)
- T1 FAIL for `vwap` (+5.13 vs +9.03 pts/trade 2011-24; +6.02 vs +8.78 incl. 2025-26). `open` (5m close back through the 09:30 open,
  2R kept): 2011-24 FAIL (latest era not better), 2011-26 PASS (+9.80 vs +8.78, PF 1.50, DD 770 vs 1,109) — gain mostly 2025-26 → candidate.
- T2 FAIL: day cap 150/150, 1 position — base +855 pts/yr (+6.35/traded day); POC-side +735 pts/yr (+6.98); complement −10; 8 random
  vetoes of the same share: +704 … +1,217 pts/yr, 2 of 8 beat the filter per day (needs ≥ 95 %). 23-run batch first OOM-stalled; re-run 6 at a time.
- T3: 2015-01 → 2026-10 2,842 sessions; GOR 1,131 days, VWAP 1,615, both 827 (73 % of GOR days); same first direction 64 %;
  daily corr +0.27 (+0.43 on shared days). GOR on same-direction shared days +30.7/day, opposite +7.0, alone −4.2; VWAP same +21.4,
  opposite −27.7, alone +9.3.
- T4 (per session, 1 unit each): (a) GOR +5.99, mean/sd 0.075, 95 % 1-yr DD 1,427 · (b) VWAP +3.61 / 0.061 / 1,306 · (c) sleeves
  +8.80 / 0.085 / 1,896, 2025-26 +15.0 · (d) first only +4.69 / 0.062 · (e) GOR+MON+WEAK +14.02 / 0.084, worst day −1,264,
  DD 3,256 · (f) (c)+MON+WEAK +16.83 / 0.092 / DD 3,434. Preferred by the rule = (f); (c) is the best book with intraday stops
  (MON/WEAK have none — worst day −1,264 pts does not fit a $2,000 prop drawdown).
- POST-HOC (not pre-registered, no controls run): GOR taken only when the VWAP book has ALREADY traded the same way earlier that day:
  +23.2 per trade (n 374; 2015-18 +12.3, 19-22 +22.9, 23-24 +31.1, 25-26 +28.6) vs VWAP earlier against +8.3 (25-26 −29.4) and no
  earlier VWAP trade +12.8. To be pre-registered and forward-tested before any use.
