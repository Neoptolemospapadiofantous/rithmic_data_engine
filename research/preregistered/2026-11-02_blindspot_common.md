# 2026-11-02 — Blind-spot audit: common method for the three blindspot_* tests (written BEFORE any run)

Why these three: the search-space audit (2026-11-02) found that edge_lab's grammar — one symbol, one position, market entry at a
bar open with the direction known, stop in points / target in R, no daily P&L stop, no scaling, no second leg — cannot express
(a) an NQ trade driven by the NQ/ES hedged residual, many times a day (NQ only — founder scope 2026-11-02), (b) mean reversion that scales in and stops on daily P&L, and
(c) direction-agnostic stop-order brackets that fill AT the level. The ledger also shows the day's RANGE is forecastable at the
open (session_patterns: R² ≈ 0.18) while direction is not, and no test has used a range FORECAST as the regime switch.

- Data: data/edge_lab/cache NQ.csv / ES.csv (NQ.c.0 / ES.c.0 1m, read-only), RTH 09:30–15:59 ET, days with ≥ 380 bars
  (both markets for the spread test). Scratch Python outside the repo (session scratchpad audit_space/).
- Cost (real, no ATR rescaling): NQ 1.0 pt per contract round trip, ES 0.35 ES pt per contract round trip.
- Range forecast (tests 2, 3): ridge (λ = 1, standardised) of log(RTH range / ATR14) on log(prior range/ATR),
  log(overnight 18:00–09:29 range/ATR), |gap|/ATR, log(mean of 5 prior ranges/ATR); refit every January on all earlier
  days; quiet / loud = prediction in the bottom / top third of that fit's in-sample predictions. P = ATR × exp(prediction).
- Walk-forward: each month trades the variant with the best net over the previous 12 months; out-of-sample 2011-07 → 2024-12.
- PASS (all): WF net > 0 on ≥ 30 trades and PF ≥ 1.05; beats 200 random-direction seeds (each trade's gross sign flipped at
  random, same entry/exit times, cost kept) ≥ 95 %; beats 200 random-day seeds (same entry minute, holding minutes and
  direction on a random other ok day of the same month, time exit) ≥ 95 %; eras 2011-18, 2019-22, 2023-24 each > 0;
  holdout 2025-01 → 2026-10-15 net > 0, looked at ONCE with the rule the walk-forward would run.
- Reported per test: trades/yr, WR, avg net pts, PF, years positive, holdout.
