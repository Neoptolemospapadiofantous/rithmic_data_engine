# Large gap that fails after 10:00 → trade the gap fill (pre-registered 2026-11-19)

Founder, after 2026-11-19 (gap up +473.5 = 0.77 ATR, high 09:51, lost the open after 10:00, gap filled 10:35,
closed −1,075): "sure" to testing whether that pattern pays.

Differs from 2026-11-18 `gap_fade_early_move` (fixed-time check at 09:45/10:00/10:30, gaps ≥ 0.15 ATR, cost 1.5 pts):
here the trigger is an EVENT after 10:00, gaps are LARGE, cost is the measured $5/contract.

## Rule (fixed before the run)
- Data: `bars_1m` NQ (ES cross-check), RTH 09:30–15:59 ET, sessions ≥ 380 bars, prior session ≤ 5 calendar days back.
- Gap = (09:30 open − prior RTH close) / ATR14 (mean of the prior 14 RTH ranges). Large: |gap| ≥ 0.50 (primary);
  0.30 and 0.75 reported as sensitivity.
- Gap up (gap down is the mirror): the session high so far must have been set before 10:00. Signal = first 1-minute
  bar starting 10:00…11:29 whose close is below the 09:30 open, with the gap still unfilled (no low ≤ prior close yet)
  and the session high still from before 10:00. Entry = that bar's close. Short.
- Stop: A = session high so far + 0.25 (primary); B = 0.15 × ATR14.
- Exit: X1 = target the prior close (gap fill), else close of the 15:54 bar (primary); X2 = hold to 15:54, no target.
  Stop and target in the same bar → stop.
- Cost 0.25 pt NQ / 0.10 pt ES per round trip. Results in R (risk = |stop − entry|) and points.
- Periods 2010–19, 2020–24, 2025–26.
- Control: the same trigger on SMALL gaps (|gap| < 0.20) — "lost the open after a pre-10:00 high", no gap.

## Pass (primary cell = |gap| ≥ 0.50, stop A, exit X1, both sides pooled, NQ)
1. Net R > 0 in all three periods, and t ≥ 2.0 over 2010–26.
2. Beats the small-gap control in every period.
3. ES primary cell positive in at least 2 of 3 periods.
Fail any → FAIL. Sensitivity cells are reported, never used to rescue the primary.
