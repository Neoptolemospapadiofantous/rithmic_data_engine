# 2026-11-03 — FX risk-on/off as a confirm for the 10:00 pair and the gap retest (queue item 8)
Written BEFORE the run. Prior from the gaps review: "FX intraday as a confirm for the 10:00 pair". USDJPY up / EURUSD down = dollar bid;
for equities the cleaner risk proxy is USDJPY (yen sold = risk-on). Feature at 10:00 ET: move 08:00 → 09:59 in own-ATR units (HistData 1m
bid, NY clock, calibrated 2026-11-02). Agree = sign(USDJPY move) == trade direction and |move| ≥ 0.1 own-ATR. EURUSD is a second read
(agree = sign(−EURUSD move) == direction, the dollar-bid ⇒ risk-off reading is ambiguous, so it is reported, not used for a verdict).
Legs: pdm_mom, pdm_gap (wf trades at 1R as in the plan), gap_or_retest (its entries come after 09:35; same 10:00 feature is NOT known
before every entry, so for the gap retest the 08:00 → 09:29 move is used instead).
Bar: agree − disagree ≥ +0.10 R with two-sample t ≥ 2.0 in 2011-24 AND the same sign in 2025-26, on USDJPY.

## Results (appended) — out/fx_confirm.txt
**FAIL.** USDJPY agree − disagree in 2011-24: pdm_mom −0.06 R (t −0.45), pdm_gap +0.06 (t 0.53), gap retest −0.07 (t −0.84). EURUSD reads
are no better (t ≤ 0.9) and flip sign in 2025-26 on pdm_mom. FX direction in the 08:00 → 10:00 window carries nothing for the NQ legs.
