# 2026-11-09 — Cammy zones with wide stops (written before the run)

Founder: "sure test it" — the follow-up named in 2026-11-08_cammy_grid.md: the grid's net R rose monotonically with the stop and was
still negative at its widest (0.20 ATR); the best region (tolerance 0.05, grade A, stop 0.20) was positive on NQ NY only since 2019.
That region was PICKED from those results, so this test is judged on the full history, 2010-18 included, not on 2019-26.
Program research/programs/cammy_wide.py, read-only; zones, touch and fill rules exactly as cammy_grid.py / cammy_vp.py.

## Fixed (no search)
NY window 10:00-14:30 (flat 15:55), zone tolerance 0.05 ATR, profiles PW / PD / ON / DEV, limit at first touch, one position at a time,
≤ 3 trades a session, shelf rule ON (his rule), no context filter. Costs NQ 1.36 + 0.5 on stops, ES 0.5 + 0.25.

## Cells: stop beyond the far zone edge {0.30, 0.50, 0.75} ATR × target {1R, 1.5R, 2R, T2} = 12 (Bonferroni 0.05/12)
PRIMARY grade A (≥ 3 profiles), NQ decides (the region was found on NQ), ES confirms.
Shown for information only (not judged): stop 0.20 (the grid's edge, reference), grade B+ (≥ 2), shelf OFF.

## Bar (a cell passes only if all hold)
NQ net R/trade > 0 in 2010-18, 2019-22 AND 2023-26; t ≥ 3; PF ≥ 1.2; ≥ 20 trades/yr; random-direction control (same entries,
direction flipped at random, stop/target mirrored, 1000 draws) ≥ 99.6 %; ES same cell net R 2019-26 > 0.
Also printed: win rate, avg win/loss, points and $ per trade at today's size, trades/yr, per-year net R.

## Results
(appended after the run)

### Run 2026-11-09 (programs/cammy_wide.py → out/cammy_wide_ny_{nq,es}.txt). **All 12 cells FAIL.**
NQ grade A (~30 trades/yr): stop 0.30 −0.10 … −0.13 R, 0.50 −0.04 … −0.05 R, 0.75 −0.04 R; no cell positive in 2010-18 (−0.04 … −0.23);
2023-26 −0.02 … +0.02; random-direction control 10-54 % (the zone's side is no better than a coin). At 0.75 ATR the four targets give the
same result: targets are rarely reached and trades end at 15:55. ES worse: −0.08 … −0.22 R, control 0.1-4 % (the zone's side does WORSE
than random on ES). Info cells (grade B+ 110-150/yr, shelf off) the same: −0.04 … −0.15 R. Wider stops shrink the cost in R toward 0 but
the gross edge in R is ≈ 0 or negative, so net R approaches 0 from below and never crosses. (The pts/$ columns scale by NQ's ATR 479 —
wrong for ES; read ES in R only.) The NQ "positive since 2019" region of the grid was a small-sample walk-forward pick, not repeated here.
