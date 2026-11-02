# 2026-11-02 — Blind spot 1: intraday NQ/ES hedged-spread mean reversion, many trades a day (written BEFORE the run)

**Why (who is forced):** index-arbitrage and ETF/basket desks keep NQ and ES priced off the same large-cap stocks; a sector
flow (QQQ-only creations, mega-cap news) pushes one index away from the other for minutes, then basket arbitrage pulls the
residual back. The NQ leg alone keeps the market move as noise; the residual decides only the side and the timing.
Not in the ledger: `nq_es_spread` (2026-11-02, one check at 13:00, hold to close, ATR-normalised, failed) and NQ-only
divergence trades — never a beta-hedged two-leg spread traded on its own intraday mean.

**Rule:** β = OLS slope of NQ on ES 1-min log returns over the prior 20 ok days (fixed for the day). s = ln NQ − β ln ES on
1-min closes; z = (s − mean of the last 60 closes of s) / sd of those 60. From 10:30 to 15:30, |z| ≥ k at a close →
next bar's open: trade NQ ONLY toward the spread mean (z > 0 = NQ rich vs ES → short 1 NQ; z < 0 → long 1 NQ). Exit at the next open after z crosses 0, or after 60 minutes, or 15:55. One spread at a time, ≤ 5 a day, no stop.
P&L in NQ points per 1 NQ; cost 1.0 pt per round trip.
**Grid:** k ∈ {2, 3} → 2 variants. Method and pass bar: 2026-11-02_blindspot_common.md.
## Amendment 1 (founder scope change "NQ only", received BEFORE any run of this test)
The traded instrument is NQ alone; ES is only the signal input (the hedged residual). The two-leg version is not run. This
makes the test the multi-trade, rolling-β-residual, short-hold form of the failed single-check NQ-toward-ES divergence ideas.

## Result (2026-11-02, run once incl. holdout) — FAIL at screen
IS k=2: 1,076 trades/yr, WR 48.7 %, −1.24 pts, PF 0.82; k=3: 279/yr, −0.82, PF 0.88. WF 2011-07→2024: 304/yr, WR 50.6 %,
avg −0.91 net, PF 0.88, 3/14 years +; eras −2,292 / −2,028 / +465; direction 63 %, random day 34 %. Holdout 339 trades +3.80,
PF 1.20 (one look; 2023+ turning positive is noted, not a pass). Gross ≈ 0 per trade: the residual reverts, but NQ alone
does not move toward it by more than noise; 1 pt cost kills it. Scratch: session scratchpad audit_space/tests.py, t1.txt.
