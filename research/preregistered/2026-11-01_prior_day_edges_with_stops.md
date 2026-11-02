# Uncorrelated NQ edges keyed on yesterday, with stops (2026-11-01, fixed before the run)

Founder: "find other uncorrelated ways to trade the NQ where we have a lot of data". The 10:00 pair is the opening move on a
straight morning; these use only facts known before 09:30 (yesterday's close / range, VIX, weekday), enter at 09:30 long and carry a
stop (0.25 / 0.5 ATR) and a target (1R / 2R) so they can live in a 25K account. NQ 1m 2010-07 → 2024-12 (2025-26 sealed), ES confirm.

1. pd_weak_stop — yesterday's IBS ≤ 0.2 / 0.3 and VIX ≥ 15 / 20.
2. pd_monday_stop — Mondays (not the roll window).
3. pd_bigdown_stop — yesterday's close-to-close fell ≥ 0.5 / 1.0 ATR.

Judged by readiness v1 at the live 3.5-pt cost, then by daily P&L correlation with the pair (want ≤ 0.2) and the share of
sessions it adds where the pair does not trade. 24 variants; nothing tuned after the run.

## Results (appended after the run)
All three FAIL readiness: pd_weak_stop walk-forward PF 0.90, t −0.9; pd_monday_stop PF 1.05, t 0.4; pd_bigdown_stop PF 1.03, t 0.2;
live-cost PF 0.82 / 0.90 / 0.93; none beats random direction (68-96 % < 99 %). With a stop the prior-day edges disappear.
