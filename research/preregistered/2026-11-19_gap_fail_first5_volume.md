# Does first-5-minute volume separate the large gaps that fail? (pre-registered 2026-11-19)

Founder: "yes" to one look, after the online check surfaced Mesfin's Volatility-Volume-Gap classifier
(arXiv 2605.11423: large gap + heavy first 5-min bar + large first-30-min move → the session peaks and gives back).
Base = the LEAD of preregistered/2026-11-19_large_gap_fail_after_10.md, primary cell unchanged
(|gap| ≥ 0.50 ATR, stop beyond the pre-10:00 extreme, target the prior close, else 15:54; NQ 0.25 pt, ES 0.10 pt).

## Features (known at 10:00, before any entry)
- V = volume of 09:30–09:34 / mean of the same five minutes over the prior 20 sessions.
- M = |09:59 close − 09:30 open| / 09:30 open.
- "High" = at or above the expanding 66.7th percentile of all PRIOR sessions (≥ 60 sessions of history), as in the paper.

## Looks (two, no others)
1. PRIMARY — volume only: lead trades on high-V days vs the rest.
2. SECONDARY — full classifier: high-V AND high-M vs the rest.

## Pass (primary, NQ; periods 2010–19 / 2020–24 / 2025–26)
- High-V trades > 0 R in all three periods, AND better than the rest by ≥ 0.10 R in all three periods,
  AND ≥ 20 high-V trades in each period.
- ES: high-V better than the rest in at least 2 of 3 periods.
Fail any → FAIL; the lead stays as it is (no filter). The secondary look is reported, never used to rescue.
