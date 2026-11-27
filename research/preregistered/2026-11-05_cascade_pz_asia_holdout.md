# Pre-registration — holdout confirmation of cascade_pz_asia (written 2026-11-05, BEFORE the holdout is opened)

Founder: "sure lets do it". Source: 2026-11-05_session_premium_discount.md — `cascade_pz_asia` failed the family-wise
control bar (99.6 % vs 99.83 %) on 2010–24. This is ONE idea, ONE frozen variant, judged ONCE on the untouched holdout.

## Frozen rule (`research/ideas/cascade_pz_asia_ho.json`)
so_cascade checks (09:50 |px − open| > 0.2 ATR; 10:30 / 11:00 / 11:30 > 0.3 ATR; direction = sign(px − open)), taken only
when a long is BELOW / a short ABOVE the midpoint of the 18:00–02:00 ET high / low; stop 0.25 × ATR, target 3R, one trade,
flat 15:55, NQ, real cost 1.0 pt. No grid — k1 0.2, k2 0.3, stopk 0.25, rr 3 (the best in-sample variant).

## Data
2025-01-01 → the last day in the cache (2026-11-05 export). NQ has no data 2026-03-20 … 2026-09-18.

## Pass rule (single test, decided now)
PASS only if ALL hold on the holdout trades:
1. ≥ 30 trades (fewer → INCONCLUSIVE, not a pass; it then waits for forward paper trades),
2. net per trade > 0 at the real cost,
3. beats random direction in ≥ 95 % of 1000 seeds AND random time or random day in ≥ 95 %,
4. net per trade ≥ the ungated cascade's (same frozen variant, same days; reference run `so_cascade_ho_ref`, scratch).
Edge_lab's walk-forward, robustness and prop gates are reported but are NOT the decision (one variant, short window).
PASS → paper fleet candidate (forward ≥ 40 trades per the readiness standard); never live without the founder.
FAIL → closed; no re-tuning on this holdout.

## Result
(appended after the run)
Run 2026-11-05, opened once. The frozen variant over every holdout day (edge_lab's screen line; its walk-forward needs a
12-month lookback and so traded only 7 of them — not used for the decision):

| | trades | net pts/trade | PF |
|---|---|---|---|
| cascade_pz_asia_ho (Asia filter) | 43 | **−3.68** | 0.93 |
| so_cascade_ho_ref (no filter, same variant, same days) | 234 | +11.54 | 1.25 |

Rule 1 (≥ 30 trades) holds; rule 2 (net > 0) FAILS; rule 4 (≥ the unfiltered cascade) FAILS by 15 pts/trade.
**FAIL — closed.** The Asia filter removed the cascade's profitable trades on the holdout; the in-sample +10.10 was luck of
a best-of-30 × 54 search. No re-tuning on this holdout (it is now spent for this family). Report:
data/edge_lab/reports/cascade_pz_asia_ho.md.
