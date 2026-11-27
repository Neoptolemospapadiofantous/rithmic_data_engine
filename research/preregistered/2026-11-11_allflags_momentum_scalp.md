# "All flags" (1m, /flags/research) traded as the 10:00 momentum scalp, 10:00-11:00, daily win / loss stops
(pre-registered 2026-11-11, before any run)

Founder: "momentum scalp on … all flags from /flags/research" (1m chart, "all flags" ticked) → "until 11 max and daily win stops and
loses. test that as well".

## Known before this run (do not re-litigate)
2026-11-10 allflags_after10: all flags on the 10:00 side with a 2× pole target — the side is the edge; the flags add nothing over
random entries on the same side (D1 primary FAIL; D2 = gap + momentum-scalp side: 2010-19 ≈ 0, 2020-26 t 2.7). The 10:00 momentum
scalp (scalp_m1_1000) itself: 2011-24 +2.8 to +5.7 pts/trade, 2025 strong, 2026 weak (holdout seen today).

## Program
research/programs/allflags_mscalp.py → out/allflags_mscalp.txt. Reuses allflags_after10.py's `detect_all` (the page's flags.ts
detectAll, ported line by line), `sessions` and `sim_exit` unchanged. Data: the HOLE-FILLED NQ cache
(databento_20261110/edge_lab_filled/cache/NQ.csv, ET wall clock), 2010-07 → 2026-11-05. 1m chart only (the page's 1m).

## Side (the momentum scalp's own read at the 09:59 close — no gap rule)
er = |c_t − c_{t−45}| / Σ|Δc| over the last 45 1m bars ≥ 0.3; side = sign(c_t − c_{t−45}); price on that side of the 09:30-09:59 VWAP
AND of the 09:30 open. Otherwise no trades that day.

## Trades
All flags on the side, break bar 10:00 ≤ t < 11:00 (entry stop 1 tick above the pause high, fill = max(entry, bar open)). One position
at a time. Flat 15:54. Cost $5 = 0.25 pt. ATR = prior 14 sessions' RTH range.
Exits (4): POLE = flag stop, target 2 × pole (reference); SC = stop 0.10 ATR, target 0.07 ATR (the scalp's middle grid point);
S11 = 0.10 / 0.10 ATR (1:1); WIDE = 0.30 / 0.10 ATR. Same-bar stop and target = stop.
Daily rules (9): stop the day after W winners (W = 1, 2, none) × after L losers (L = 1, 2, none).
36 cells. Reference rows: the scalp itself (one entry at the 10:00 open on the same side) with each exit.

## Control
Per cell, 50 seeds: the same number of entries per day at random 1m bars in 10:00-11:00 on the same side, entered at that bar's
close, same exit distances (ATR-based exits are identical; POLE uses that day's flag risk / target), same daily rules.

## Verdict (fixed now)
A cell PASSES if net $/trade > 0 with t ≥ 2 in BOTH 2010-19 and 2020-26, 2025-26 > 0, AND its 2010-26 $/trade beats the 90th
percentile of its random control. 36 cells → a lone pass with t < 3.0 (2010-26) is a candidate only. t > 10 means a bug.

## Result 2026-11-11 (after the run; rules unchanged) — 0 of 36 cells pass
out/allflags_mscalp.txt, 596 side days 2010-26, 1 NQ at $5. Every cell is BELOW its random-entry control's 90th percentile, i.e. the
flags add nothing over a random entry on the same side in the same hour. Best per exit (2010-26 $/trade, t, control p90):
POLE W2L1 +116.5 t 2.36 (ctl +124.9; 2010-19 t 1.4, 2025-26 +23); SC all ≤ +2.1 (win 56-59 %); S11 W-L1 +24.3 t 2.01 (ctl +50.4;
2010-19 t 0.7); WIDE W-L1 +52.9 t 3.08 (ctl +80.8; win 78 %; 2010-19 +17.0 t 2.27, 2020-26 +92.0 t 2.63, 2025-26 +141 t 1.77).
Daily rules: stopping after the FIRST loser (L1) is the best rule in every exit; win stops change little.
Reference, not a cell: the scalp itself (one entry at the 10:00 open, fixed 0.30/0.10 ATR) +86.8 $/trade t 3.70, 82.6 % win,
2010-19 t 2.03 — better than every flag cell. Waiting for a flag break inside 10:00-11:00 gets a worse entry than taking the move at
10:00. Deviation: the control draws up to 3× the day's flag count of random bars (the daily rule then stops it), so control trade
counts are close to, not exactly, the flag counts.
