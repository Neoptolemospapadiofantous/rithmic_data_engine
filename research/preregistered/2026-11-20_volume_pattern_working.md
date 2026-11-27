# The "quiet, then loud" volume pattern on every working strategy (pre-registered 2026-11-20, before the run)

Founder, after 2026-11-20_small_box_validate.md: "test this for all working strategies with the volume". The pattern that held on the
box break (volume dries up, then the trigger bar is loud) is ported to each working strategy's own entries. Every number below is ours.
Already closed and NOT re-run: day RVOL / not-drying-up / climax / volume-against skip rules on arm F flags and the 10:00 trade
(2026-11-19_volume_patterns_hand, 0 of 12), flag volume gates (2026-11-08, 2026-11-09). New: this two-step pattern, clock-adjusted.

Program research/programs/volume_pattern_working.py → out/volume_pattern_working.txt. Read-only.
Volume: hole-filled 1-minute caches NQ.csv / ES.csv (ET wall-clock epochs). Trades (existing lists, not re-run):
- edge_lab full-history screen trades of 2026-11-02, data/readiness/reports/<id>__full.trades.csv (gross_pts as written): so_cascade,
  cascade_noon, strong_open, gap_or_retest, gap_breakout, bdh_opt, flag5_trend (NQ); es_cascade, es_gap_or_retest (ES).
  These lists have no trades in the old cache hole 2026-03-20 → 09-18 and end 2026-11.
- arm F flags: out/flags_abkcfg_trades.csv. 10:00 momentum: rebuilt as in volume_patterns_hand.py (signal 09:59, entry 10:00, bracket).
- NOT APPLICABLE: weak_day_long, monday_long, es_weak_day (enter at the open — no session volume before the entry).
Only entries 09:45-15:30 ET with 21 gap-free minutes before them are read.

## Read (known at the close of the minute before entry; e = entry minute)
Window = the 20 minutes e−21 … e−2; trigger bar = e−1. CLOCK EXPECTATION per minute = its mean volume over the prior 20 sessions.
- QUIET: (mean of the window's last 10 ÷ its first 10) ÷ (the same ratio of the clock expectation) ≤ 0.8.
- LOUD: (trigger bar ÷ window mean) ÷ (the same ratio of the clock expectation) ≥ 1.5.
- PATTERN = QUIET and LOUD. The clock-adjusted form is the verdict read because most of these strategies enter at fixed clock times.
Printed without a verdict: QUIET alone, LOUD alone, the unadjusted pattern.

## Result unit
Net points per trade after $5 (NQ 0.25 pt, ES 0.10 pt) ÷ ATR14 of the day, × 100 ("% of a day's range"); net points printed beside it.

## Pass (per strategy, 11 looks, ≈ 0.3 false PASS by chance)
PATTERN trades > 0 in 2010-19, 2020-24 AND 2025-26 · above the strategy's other trades in BOTH 2010-19 and 2020-26 · Welch t ≥ 2 for
pattern vs the rest on 2020-26 · ≥ 10 pattern trades a year. A PASS is a size-up / take-only candidate for a forward record, not a rule.
Also printed: whether the REST is still positive (if yes the pattern can only be a size hint, never a skip). No other windows or
thresholds after this run.

## Results
### Run 2026-11-20 (out/volume_pattern_working.txt)
**0 of 11 strategies pass.** The full pattern (quiet 20 minutes, then a loud trigger bar, clock-adjusted) appears on only 0-4 % of
these strategies' entries = 1-4 trades a year, so it cannot carry a rule on any of them; where there are a few dozen cases it is not
better: strong-open cascade −3.81 / −1.20 % of ATR (n 38 / 8) vs the rest +2.84 / +6.27; cascade + noon 2020-26 −12.1 vs +5.2 (t −2.0);
gap or retest −1.36 / −0.70 (n 37 / 10) vs +4.10 / +8.58; gap breakout −5.4 / −5.2; ORB best-of +0.76 / +7.57 / −6.69 (n 28 / 9 / 4);
5m flag +4.9 / +2.3 vs +5.7 / +6.5; ES cascade +17.4 / −27.9 / +10.0 (n 33 / 5 / 5); ES gap or retest +4.9 / +24.6 (n 45 / 9, t +1.43).
Arm F flags 9 cases and the 10:00 trade 10 cases in 16 years.
Pieces (no verdict): QUIET alone and LOUD alone change sign between periods on every strategy (e.g. cascade quiet +4.1 / +9.6 / −7.6,
loud −1.9 / +2.6 / +15.0); the rest of every strategy stays positive, so nothing here is a skip either.
Reading: the pattern belongs to a consolidation that breaks (the box). These strategies enter on a level, a clock time or a pullback,
where a 20-minute lull followed by a volume burst almost never lines up with the entry minute. Closed for these strategies.
