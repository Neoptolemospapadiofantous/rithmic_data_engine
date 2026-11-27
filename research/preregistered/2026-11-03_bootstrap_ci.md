# 2026-11-03 — How sure are the per-account numbers? Block-bootstrap confidence intervals (plan to-do A3)

Written before the run. Read-only. Program `research/programs/bootstrap_ci.py` (fast_ideas2.py simulator, DLL-fixed).

## Method (fixed now)
History 2019-01 → 2024-12 sessions. One synthetic history = 21-session (≈ 1 month) blocks drawn with replacement from that span until it is
as long as the real one (keeps within-month streaks). On each synthetic history run Lucid Flex 50K, book M eval (3 MNQ) + funded G2 (2 MNQ)
and G2E1, starting every 10th session, 12 months each: ≤ 3-month first-payout %, never-paid %, mean net $ per account. 200 histories, seed
20261103. Half edge (the plan's assumption) and full edge. Report the 5th / 50th / 95th percentile of each.

## Reading
Pure description, no pass/fail. If the 5th percentile of mean net $ at half edge is ≤ 0, the plan's "positive EV" claim must say "likely,
not certain" in docs/plan_2026-11-03.md.

## Results
(appended after the run)
Run 2026-11-03 ~15:17 ET as written, 200 histories (out/bootstrap_ci.txt). Starts every 10th session inside 2019-24 only, so the "real"
row differs slightly from earlier tables (+$493 vs +$627 — those also started near the end and ran into 2025).

| Lucid Flex 50K, book M eval | ≤ 3 months % (p5 / p50 / p95) | never paid % | mean net $ per account-year | P(mean ≤ 0) |
|---|---|---|---|---|
| G2, half edge | 17 / 31 / 43 | 25 / 45 / 63 | +103 / +370 / +770 | 0 % |
| G2E1, half edge | 25 / 39 / 53 | 33 / 51 / 67 | +116 / +370 / +840 | 0 % |
| G2, full edge | 25 / 41 / 55 | 17 / 32 / 52 | +211 / +606 / +1,220 | 0 % |
| G2E1, full edge | 36 / 50 / 63 | 25 / 38 / 54 | +306 / +745 / +1,421 | 0 % |

**Reading.** The order of history alone moves the answer a lot: at half edge, the chance of a payout within 3 months is anywhere from ~1 in 6
to ~2 in 5, and "never paid" from 25 % to 63 %. The MEAN per account stays positive in every resampled history (5th percentile +$103), so
the plan's positive-EV claim holds against path luck. It does NOT cover the risk that the edge itself is smaller than half the measured one
(the zero-edge controls elsewhere are that case). Planning figure: ~1 in 3 paid within 3 months, about half never paid, +$100-800 a year
per account at half edge.
