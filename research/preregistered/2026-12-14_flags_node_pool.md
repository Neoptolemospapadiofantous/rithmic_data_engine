# Gap-side flags × a wide pool of nodes and levels (pre-registered 2026-12-14, before any run)

Founder 2026-12-14, after `flags_on_nodes` (FAIL 0 of 7): "show me all the tests we did for these. and expand the test pool".

## On record: flag_on_level 0 of 11, flag_on_level_all 0 of 44, flagimp_vprofile 0 of 6, flag_node_density 0 of 4, flags_on_nodes 0 of 7.
This run widens the pool to 32 level families × 8 positions = 256 cells in ONE run with a family-wise bar and a placebo null.

## Flags: exactly `flags_on_nodes.py` (gap-side list, entries < 11:00, stop ≤ 40, from 2011-07, no Fed / expiry-week days; R = (pts − 0.25) / stop).

## Level families (nothing uses a bar at or after the entry bar)
Yesterday (RTH): POC, VAH, VAL, HVN, LVN (vp_node_touches definitions) · PDH, PDL, PDC, PDM (high, low, close, midpoint).
Overnight (18:00 → 09:29): ONPOC, ONH, ONL, ONVAH, ONVAL.
Wider: PWH, PWL (prior calendar week's RTH high / low) · C5POC, C5VAH, C5VAL (profile of the prior 5 RTH sessions together) ·
NPOC (POCs of the prior 10 sessions that no later RTH session has traded through) · R100 (multiples of 100 points).
Gamma (quarterly NQ options): GKING, GWALL (put wall for longs, call wall for shorts).
Today, from bars before the entry bar: OPEN (09:30 open) · OR5H, OR5L (09:30–09:34) · OR15H, OR15L (09:30–09:44, entries from 09:45) ·
VWAP (RTH, typical price) · DPOC (developing RTH POC, ≥ 15 bars) · HOD, LOD (session extremes so far).

## Positions (d = side × (entry − level) / ATR14)
BEHIND within 0.05 / 0.10 / 0.15 / 0.25 (0 ≤ d ≤ b): the level backs the flag. AHEAD within the same four (−b ≤ d < 0): the level is in the path.

## Statistic and verdict
Per cell: kept (flags in the position) against rest. t = Welch t of kept − rest on P1 + P2 (2011-07 → 2024) pooled.
PLACEBO: 20 seeded random levels per day (prior close ± 1 ATR, seed 20261214) through the same 8 positions = 160 placebo cells.
Cell SEPARATES when all hold: kept ≥ 40 flags in P1 (2011-18) and in P2 (2019-24) and ≥ 10 in P3 (2025-26); kept − rest has the same
sign in P1, P2 and P3; |t| ≥ 3.9 (two-sided 0.05 over 256 cells); |t| above the largest |t| of the 160 placebo cells.
t > 0 = "take only these", t < 0 = "skip these". Program verdict: PASS when at least one cell separates.
A pass is a candidate for a dry record and an account-level test, never a live change.

Program research/programs/flags_node_pool.py → out/flags_node_pool.txt (+ out/flags_node_pool_cells.csv, every cell). One run.
