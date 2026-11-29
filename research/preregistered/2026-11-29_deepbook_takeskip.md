# Deep-book take/skip on the combined one-a-day book (pre-registered 2026-11-29, before any run)

Founder: "lets do it" (option 7 of the 2026-11-29 list: the old bot's deep-book features, owned and never tested, as a take/skip on a trade
that already passes). Audit 2026-11-03 "what we miss" item 4.

**WITHDRAWN 2026-11-29, before any run.** `2026-11-03_deepbook_takeskip.md` already tested the same parquet as a take/skip on the same two
signals (gap retest, 10:00 pair): FAIL 0/24. It also found the order-dynamics / flow columns (VPIN, toxicity, cancel rates …) are all zero,
never computed, so features 6-8 below are dead. Nothing was scored; the draft program is not kept in the repo.

## Why
The combined book (`2026-11-29_combined_highwr.md`, PASS) has a real side but thin per-trade edge. Can the state of the order book just
before the entry tell which of its trades to skip? The 2026-10-24 sweep of 49 inside-candle MBO features on flags found nothing; this is a
different trade, a different (deeper, L1-L10) feature file, and a FIXED short list instead of a sweep.

## Trades (frozen)
The combined book, cell T0.10 / S0.30 (the passing cell with the highest win rate), exactly as `combined_highwr.py` builds it: gap retest
owns the day if its entry is before 10:00 or the 10:00 trade has no signal, else the 10:00 trade (entry 10:00). Same fills and cost.

## Features (8, fixed now; no others are read)
From `bot/data/parquet/mbo_features_1m.parquet` (GLBX NQ MBO, 2023-02 → 2026-03), the row whose `ts_1m` (UTC → New York wall clock) is TWO
minutes before the entry minute — strictly before the entry under either bar-label convention. "Signed" = multiplied by the trade's side, so
+ means the book leans the trade's way.
1. `tf_flow_imbal_300s` signed   2. `tf_net_flow_300s` signed   3. `bk_imbal_l5` signed   4. `bk_imbal_l10` signed
5. `ms_pressure_divergence` signed   6. `ms_flow_momentum_10s` signed   7. `ms_vpin` unsigned   8. `ms_toxicity` unsigned
A trade with no feature row (missing minute, NaN) is dropped from this test only.

## Split
TRAIN = trades 2023-03-01 → 2024-12-31, TEST = 2025-01-01 → last trade with features. On TRAIN, per feature: the median, and which half
(above / below) has the higher mean net — that half is the KEEP half. Both frozen, then applied to TEST.

## A feature passes when ALL hold on TEST
1. ≥ 40 TEST trades in the keep half.
2. Keep-half mean net > 0 and > the skip-half mean net.
3. Keep-half mean net > the mean of all TEST trades by a permutation test: 5,000 random halves of the same size (seed 20261131), one-sided
   p ≤ 0.05 after Holm over the 8 features.

VERDICT: PASS (features …) if at least one passes, else FAIL. A pass earns a forward record, not a rule change.

## Printed without a verdict
Per feature: TRAIN median and keep side, TRAIN / TEST mean and win % for keep and skip halves, TEST trades. Coverage (how many book trades
have a feature row).

Program research/programs/deepbook_takeskip.py → out/deepbook_takeskip.txt. One run.
