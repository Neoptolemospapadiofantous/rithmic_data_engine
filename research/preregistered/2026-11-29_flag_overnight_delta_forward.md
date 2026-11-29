# Flags when the overnight aggressor delta agrees with the gap — forward check (pre-registered 2026-11-29; judged later, once)

Founder: "ok what else can we do with mbo data … on regims" → "yes".

## Why
`2026-11-24_gap_build.md` O1 on the FLAGS was the nearest miss of 28 reads: flags whose overnight aggressor delta (prior 18:00 → 09:29
ET, buy − sell volume) agreed with the gap earned +0.71 vs −0.51 R (2023-24) and +0.75 vs +0.27 R (2025-26), t +2.66, Holm p 0.22.

## Why not run now
That test used flags through 2026-11-05 and the bar cache's aggressor column, which carries the collector's data from 2026-09-21. So
2026-09-21 → 2026-11-05 is already used. Clean sessions start 2026-11-06 (~15 sessions to date, too few flags).

## Rule (frozen, exactly O1)
For each deployed-rule flag (the arm F 1-minute flag, `config/abk_flags_config.json`, gap ≥ 0.10 ATR): delta = Σ(buy − sell aggressor
volume) of NQ from the prior session's 18:00 to 09:29 ET, from the collector's `ticks` (`is_buy`), counted only when aggressor data
covers ≥ 30 % of the window's volume (O1's rule). AGREE = sign(delta) = gap side. R = (pts − 0.25) ÷ |entry − stop|, the replay's
flags (`wick_flag_replay_gapfill`, no GAP_FILL) on the live bar cache.

## Judged ONCE when ≥ 60 flags since 2026-11-06 have a delta (expected ~March 2027)
PASS when: AGREE mean R − DISAGREE mean R > 0 with a two-sided random-drop p ≤ 0.10 (3,000 draws, seed 20261129), ≥ 20 flags in each
group, and AGREE mean R > 0. Else FAIL. A pass would make it a candidate flag skip rule for the evaluation; no change before then.

Program to be written at judging time: research/programs/flag_overnight_delta_forward.py → out/flag_overnight_delta_forward.txt.
