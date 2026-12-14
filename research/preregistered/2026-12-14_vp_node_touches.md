# Volume-profile nodes as first-touch entries, on the gamma-strike frame (pre-registered 2026-12-14, before any run)

Founder 2026-12-14, after the gamma-strike matrix: "lets test volume profile nodes".

## On record already (not repeated)
Profile levels as triggers have failed many ways: LVN traversal, accept / reject by bar volume, composite break, POC migration
(2026-11-02 vp_volume, all nine FAIL); resting entries beyond VA levels (2026-11-02, none of 48); value-area break and the 80 % rule
(2026-11-01); VWAP SD with profile filters (2026-11-03, 72 cells); level-to-level bounces incl. HVN (2026-11-08, FAIL — real levels beat
shifted ones but not after cost); thin / double profiles (2026-11-24); flags on levels (2026-11-25, 0 of 55).
NEW here: the SAME first-touch trade and the same placebo logic that was just run on the gamma strikes, so the two can be read side by
side — fade and through, per node type.

## Levels, known at 09:30 of session D (`edge_lab_live/cache/NQ.csv`, bins of 0.02 × ATR14, volume spread over each bar's range)
From yesterday's 09:30–15:59 profile: POC (busiest bin) · VAH and VAL (70 % value area) · HVN = a local maximum (over ± 2 bins) with
volume ≥ 1.5 × the mean bin volume inside the value area and ≥ 4 bins from the POC, the one nearest to yesterday's close · LVN = a local
minimum (± 2 bins) inside the value area with volume ≤ 0.4 × that mean, the one nearest to yesterday's close.
From the overnight profile (18:00 → 09:29): ONPOC.
PLACEBO = yesterday's close + u × ATR14, u drawn once per day from a seeded uniform on [−1, 1] (seed 20261214), redrawn while it is
within 0.05 ATR14 of any real level above.

## Trade (identical to `gamma_strike_entries.py`)
First touch 09:30 → 15:00 by a bar whose previous close was on the other side by ≥ 0.05 ATR14; filled when the bar trades through the
level by one tick. FADE = against the approach, THROUGH = with it. Stop 0.20 ATR14, target 0.40 ATR14, both in one bar = stop, flat
15:55. R = (points − 0.25) / stop distance. One trade per level per day.

## Cells: 6 levels × FADE / THROUGH = 12 judged; the placebo both ways as the reference
PASS: ≥ 60 trades in P1 (2011-18) and P2 (2019-24), ≥ 15 in P3 (2025-26); mean R > 0 in P1, P2 and P3; P1 + P2 pooled t ≥ 3.0
(about 0.0015 one-sided, 12 cells); mean R above the placebo's (same trade) in P1 and P2.
Program verdict: PASS when at least one cell passes. A pass is a candidate for a forward record, never a rule change.

Program research/programs/vp_node_touches.py → out/vp_node_touches.txt. One run.
