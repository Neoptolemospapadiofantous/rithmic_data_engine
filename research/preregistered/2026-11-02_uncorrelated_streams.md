# 2026-11-02 — Trade streams uncorrelated with the 10:00 pair (pre-registration)

Goal (founder: 25K eval blows ~63 %; "better strategies, higher WR / P&L"): find a stream whose DAILY P&L is
uncorrelated with the 10:00 path×direction pair (1R) so combining raises the pass rate. Written BEFORE any run.

## Reference stream P (not a test)
`pair_1r_ref`: at the 10:00 decision bar, gap side (|gap| ≥ 0.1 ATR, !rollwin, price on the gap side of the open) else
momentum side (er(1,45) ≥ 0.3, with VWAP and the open); path |px−open|/(hod−lod) ≥ 0.55; stop 0.25 ATR, target 1R,
flat 15:55 (= live `pd_source both`, `tp_r 1`). NQ, 2010-07 → 2024-12 walk-forward export; daily net pts per date.

## Pass bar (the founder's, fixed)
Walk-forward 2010-07 → 2024-12 positive with WR ≥ 50 % or PF ≥ 1.3; positive in ≥ 70 % of calendar years;
edge_lab controls clean (its gate 3, or for programs: beats 200 random-direction seeds ≥ 95 %); holdout 2025-01 → today
net > 0 on ≥ 30 trades, looked at ONCE per final candidate; Pearson correlation of daily net (0 on no-trade days, union of
both streams' trading days 2011-2024) with P ≤ 0.2. Cost real: NQ 1.0 pt, ES 0.35 pt per round trip, no ATR rescaling.

## Tests (variants counted)
- B1 `es_nonpair` (1 variant): the same pair rule on ES, taken only on dates the NQ pair does NOT trade.
  Why: ES index arbitrage / SPX flows can make a straight ES morning on days NQ's path is not straight.
- B2 `pair_sar` (2 variants: target 1R / 2R): on a pair day whose stop is hit before 12:00 ET, reverse at the next bar's
  open, stop = the pair's stop distance, flat 15:55. Why: a failed straight-path move traps the 10:00 momentum buyers/sellers;
  their stops fuel the other way. Anti-correlated by construction.
- B3 `lunch_break` (4 variants: stop 0.25 / 0.4 ATR × target 1R / 2R): 12:00–13:00 range; first 5-min close beyond it
  13:00–14:30 ET → that way, flat 15:55. Why: afternoon program / pension rebalancing flows start after the lunch lull.
- B4 `nq_es_spread` (2 variants: k 0.3 / 0.5): at 13:00 ET z = NQ (px−open)/atr − ES (px−open)/atr; |z| ≥ k → short
  the leader, long the laggard (3 MNQ vs 5 MES ≈ dollar-neutral at 2024 prices; cost 1.0 + 0.35 pt per leg-contract), hold to
  15:55. Why: index-arb and sector-rotation flows mean-revert the NQ/ES relative move intraday; market-neutral by design.

## Audit only (previously tested; correlation with P never computed; holdout ALREADY SEEN — reported, not a new pass)
- A1 `eu_close_cont` fixed (k 0.3, stop 0.3 ATR, flat 15:55).
- A2 `overnight_drift_s25` fixed: long 18:00 → 07:30 ET, stop 0.25 ATR (the time_of_day_grid survivor).

Total new variants: 9 (B1 1, B2 2, B3 4, B4 2). Closed doors NOT re-run: ES 10:00 trades standalone (README row 574),
untouched markets (625), Europe/Asia context (662), BTC (649), overnight/night grid, crypto, afternoon continuation
13:30/14:30 (batch 3), 14:00/15:00 trend-day entries, reversal set, last half hour, calendar anomalies, choppy-morning set,
prior-day edges, London/Asia flags and ORBs.

## Amendment 1 (written after B1-B4 and A1-A2 all failed, before running the items below)
- A3 audit (no new variants; holdouts already seen): daily correlation with P of the existing specs `gap_or_retest`,
  `gor_early`, `orbx15_gap`, `ib_break`, `monday_long` (their own grids, walk-forward 2010-24).
- B5 `gor_nonpair` (1 variant, gor_early stop 0.25 ATR, 2R): the gap retest taken only on dates the NQ pair has no 10:00
  trade. Why: on days the morning path is not straight the gap repositioning finishes via a retest instead. Its holdout is
  the 2025-26 subset of those dates (gap retest's overall 2025-26 has been seen before → flagged as partly seen).
New variants total: 10.
