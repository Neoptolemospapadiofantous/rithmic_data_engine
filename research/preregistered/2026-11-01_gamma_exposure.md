# 2026-11-01 — Dealer gamma exposure (GEX) as a pre-open regime on the gap strategies (founder: "what about gamma")
Written before any data was looked at. Until now GEX was untestable here (no options open interest by strike). A free end-of-day QQQ
options chain history exists (GitHub philippdubach/options-data, 2008 → 2025-12, open interest + IV per contract). Plan:
- Naive GEX per session from the PRIOR close's chain: Σ_calls OI × Γ × 100 × S² × 0.01 − Σ_puts OI × Γ × 100 × S² × 0.01 (dealers long
  calls / short puts assumption, SpotGamma convention), Γ = Black-Scholes gamma from the quoted IV, strike, DTE, spot. Expiries ≤ 60 days.
- Also: gamma flip = the spot level where cumulative GEX crosses zero; sign of (spot − flip); call wall / put wall distance in ATR.
- Signals, each as filter + complement on gap_or_retest and orbx15_gap (edge_lab, 2011-24 gates, 2025 holdout once — data ends 2025-12):
  g_neg: GEX < 0 (dealers short gamma → momentum amplified) · g_pos: GEX > 0 · g_below: spot below the flip · g_hi: GEX in the top third of
  its 1-year range · g_lo: bottom third. Published hypothesis to beat: momentum strategies should do BETTER when GEX < 0 / spot below flip.
- ADOPT = PASS, better than base and complement over 2011-24, 2025 ≥ base; 2 bases × 5 = 10 tests (luck bar t ≈ 2.1 — low, so a lone
  pass is a candidate). Also reported as description: NQ RTH range and 10:30 follow-through by GEX tercile.
Caveat stated now: QQQ options are a subset of NDX gamma (SPX/SPY/NDX not included) — "naive" in the industry sense.

## Outcome — NOT RUN: the free dataset no longer exists. github.com/philippdubach/options-data → 404 (API and raw README too), its
R2 host static.philippdubach.com answers "Not Found"; the search hit was a stale mirror. No other free historical options OI by strike
(SPX/NDX/QQQ) was found; CBOE sells it, Theta Data / ORATS / Databento are paid. Under the no-new-expenses rule GEX stays untestable.
What we have instead (2026-10-19 proxy study, README): high VIX / backwardation (the "dealers short gamma" states) → wider NQ ranges
(0.71–0.89 vs 0.56–0.61 ATR) and slightly more 10:30 follow-through; and today's finding that momentum earns when the VIX FELL
yesterday and ≈ 0 when it rose — consistent with the dealer-hedging story but not a test of it.
