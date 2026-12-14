# Gap-side flags taken only on a node that backs the trade (pre-registered 2026-12-14, before any run)

Founder 2026-12-14, after the node tests: "i am only taking flag trades lets say on long nodes or short nodes along side the gap".
Read as: keep the 1-minute gap-side flag only when it sits on a node — a LONG flag with a node just under the entry (a "long node"),
a SHORT flag with a node just over it (a "short node").

## On record
Flags on levels (2026-11-25): 0 of 55. Flag × volume profile (2026-11-08): 0 of 6 — 89 % of gap-side morning entries are outside the
prior value area, so profile levels rarely sit near the flag. Today's node touch tests: 0 of 12, 0 of 24; gamma strikes 0 of 3, 0 of 25.
New here: the node as SUPPORT under a flag in the gap's direction, incl. the gamma strikes, with a placebo level.

## Flags
`edge_lab_live/flags_abkcfg_trades.csv` (the gap-side list), entries before 11:00, stop ≤ 40 points, from 2011-07, not Fed or
expiry-week days (the "skip days only" rule; no gap limit, to keep the count). R = (points − 0.25) / stop distance.

## "On a node"
Node N backs a flag when 0 ≤ side × (entry − N) ≤ 0.15 × ATR14 (the node is at or just behind the entry, on the stop's side).
Node families, all known at 09:30: yesterday's POC · VAH or VAL · HVN · LVN · overnight POC (`vp_node_touches.py` definitions);
gamma: king node, put wall for longs, call wall for shorts (`gamma_strike_entries.py`); ANY = any of these.
PLACEBO = the seeded random level of `vp_node_touches.py`.
Second read, not judged: a node just AHEAD of the entry (0 < side × (N − entry) ≤ 0.15 ATR), the node as an obstacle.

## Cells: 7 judged (POC, VA edge, HVN, LVN, ONPOC, GAMMA, ANY), kept = on a node, rest = the other flags
PASS: kept ≥ 40 trades in P1 (2011-18) and P2 (2019-24), ≥ 10 in P3 (2025-26); kept mean R > rest mean R in P1, P2 and P3; P1 + P2
pooled: kept beats the same number of randomly drawn flags, p ≤ 0.007 (5,000 draws, 7 cells); the kept − rest gap larger than the
placebo's in P1 and P2. Program verdict: PASS when at least one cell passes. A pass is a candidate for a dry record, never a live change.

Program research/programs/flags_on_nodes.py → out/flags_on_nodes.txt. One run.
