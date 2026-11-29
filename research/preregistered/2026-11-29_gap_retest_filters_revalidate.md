# Gap-retest filters that passed earlier, re-validated on the current list and on the Lucid funded book (pre-registered 2026-11-29, before any run)

Founder: "wrap up the full plan, check to see if we are missing any filters that would actually benefit us. Validate all results".

## Why
The gap retest joined the Lucid Pro funded book today at 1 MNQ. `2026-11-26_macro_regimes_revalidate` re-checked the regime reads on
the four older legs (hold, cascade, flags, weak-day) — the gap retest was not in it. The ledger holds refinements of the gap retest that
passed their own earlier tests on older lists and were never checked on the hole-filled walk-forward list or on this account:
last entry before 11:00 (`gor_early` PASS vs `gor_late` FAIL, 2026-11-01), VIX fell / rose ≥ 3 % the day before (2026-11-01
regime_filters_live: +17.0 vs +9.0; "rose ≈ 0"), FOMC days (−$9 / trade on 52, 2026-10), the rebound gap (gap against the prior RTH
day, scholar round 2026-11-02, t 2.8). The take/skip model (PASS all gates 2026-11-01, built as `ts_model`) is NOT re-run here: it needs
the edge_lab feature export, and its inputs include the rebound variable.

## Data
Gap retest: `edge_lab_filled/out_filled/reports/gap_or_retest__full.wf_trades.csv` (the list of `lucid_add_legs`). Net points = gross −
0.25 − 0.50 (S1); R = net ÷ stop_pts. VIX: `data/regime/VIX_History.csv`, the last close before the session. FOMC: `cache/fomc.txt`.
Prior RTH day: `edge_lab_filled/cache/NQ.csv` (09:30 open → 15:59 close of the previous session).

## Filters (kept vs removed) — 6 reads
A1 entry before 11:00 ET · A2 entry before 11:30 ET · B prior-day VIX did NOT rise ≥ 3 % · C prior-day VIX fell ≥ 3 % (a sizing read)
· D not an FOMC day · E rebound gap (trade side opposite to the prior RTH day's open → close move).

## A filter is a CANDIDATE when ALL hold
1. ≥ 30 kept and ≥ 20 removed trades in P1 (2011-19) and in P2 (2020 →).
2. kept − removed mean R > 0 in P1, P2 and L2 (2024-11-06 →).
3. P1 two-sided random-drop p ≤ 0.05 after Holm over the 6 reads; P2 p ≤ 0.10 (3,000 draws, seed 20261130).
4. Account: the plan's funded book (flags 1 · hold 2 · cascade 1 · weak 1 · gap 1 MNQ; evaluation flags at 2 NQ; `pass_big_fund_small`
   account code unchanged, S1, $50, starts 2021-11-26 → 2025-11-05) with the gap leg FILTERED (C: gap leg at 2 MNQ on the kept days,
   1 MNQ on the rest) — paid ≤ 6 months not below the unfiltered book by more than 2 points on the main starts nor 3 points in either era.
VERDICT: PASS (filters …) if any is a candidate, else FAIL. A candidate enters the plan only on the founder's word.

## Printed without a verdict
Per filter: trades kept a year, mean R and win % kept / removed per period, the book's paid ≤ 6 months / median months / evaluations.
Entry-time histogram of the list (30-minute buckets).

Program research/programs/gap_retest_filters_revalidate.py → out/gap_retest_filters_revalidate.txt. One run.
