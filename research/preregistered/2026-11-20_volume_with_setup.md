# Volume that agrees with the setup's direction, on the working legs (pre-registered 2026-11-20, before the run)

Founder, after 2026-11-20_volume_pattern_working.md (0 of 11): "talking about volume patterns if it alligns with the set up".
Setup-aligned volume ALREADY closed and NOT re-run: flags — pole volume, pullback dry-up, breakout volume, volume coming in, volume
against, aggressors against (2026-11-08, 11-09, 11-19; flag_filters; 49 order-flow features 10-24); 10:00 momentum — six volume rules
(11-19); ORB — day RVOL and aggressor flow (10-31); cascade — RVOL ≥ 1.2 and effort vs result (10-16, 10-18); quiet build-up / loud
trigger on all legs (today). NEVER tested on the legs below: whether the volume just before entry went WITH the trade's direction.

Program research/programs/volume_with_setup.py → out/volume_with_setup.txt. Read-only. Hole-filled NQ / ES 1-minute caches; the
existing edge_lab trade lists of 2026-11-02 (data/readiness/reports/<id>__full.trades.csv: so_cascade, cascade_noon, strong_open,
gap_or_retest, gap_breakout, bdh_opt, flag5_trend; es_cascade, es_gap_or_retest). Entries 09:50-15:30 ET with 20 gap-free minutes before.

## Read (known at the close of the minute before entry)
Over the 20 minutes before entry: SHARE = volume of the minutes that closed in the trade's direction ÷ volume of all minutes that
closed up or down. WITH = SHARE ≥ 0.55 · AGAINST = SHARE ≤ 0.45 · MIXED = between.
Result unit: net points after $5 (NQ 0.25, ES 0.10) ÷ ATR14 × 100; points beside it.

## Pass (9 legs × 2 = 18 looks, ≈ 0.5 false PASS by chance)
- TAKE / SIZE-UP: WITH > 0 in 2010-19, 2020-24 AND 2025-26, above the leg's other trades in BOTH 2010-19 and 2020-26, Welch t ≥ 2 vs
  the rest on 2020-26, ≥ 10 WITH trades a year.
- SKIP: AGAINST < 0 in BOTH 2010-19 and 2020-26, not above the rest in 2025-26, ≥ 10 AGAINST trades a year.
A PASS is a candidate for a forward record, not a rule. No other windows or cut-offs after this run.

## Results
### Run 2026-11-20 (out/volume_with_setup.txt)
**0 of 9 TAKE and 0 of 9 SKIP cells pass.** Net in % of ATR14, 2010-19 / 2020-24 / 2025-26.
The volume is already WITH the trade on 70-87 % of entries (each setup triggers after a move its way), so the read separates little:
WITH vs the rest on 2020-26 — cascade +5.1 vs +7.8, cascade + noon +5.5 vs +3.8, strong open +6.9 vs +2.9 (t +0.8), gap or retest +7.2
vs +7.8, gap breakout +3.7 vs +4.5, ORB best-of +5.8 vs +6.0, 5m flag +5.7 vs +2.9, ES cascade +5.5 vs +4.0, ES gap or retest +5.3 vs +6.5.
AGAINST is 1-11 % of entries (1-25 a year). Nearest: cascade + noon AGAINST +0.46 / +0.93 / −4.81 (n 261 / 132 / 27; 2020-26 −0.05 vs
rest +5.55, t −2.03) — fails because 2010-19 is positive; a size-down lead on the late cascade checks only. Gap or retest / gap breakout /
ORB AGAINST 2020-24 −9.0 / −11.5 / −7.0 on 7-9 trades each, positive in 2010-19 — too few. Closed.
