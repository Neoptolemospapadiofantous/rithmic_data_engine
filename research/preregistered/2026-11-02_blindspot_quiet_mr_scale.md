# 2026-11-02 — Blind spot 2: mean reversion on FORECAST-quiet days, scale-in, daily stop, several trades (BEFORE the run)

**Why (who is forced):** on days the open already says the range will be small (narrow prior day, quiet overnight, no gap),
dealers / market makers are the marginal traders and inventory pressure pushes price back to VWAP; small-range days are where
discretionary prop scalpers fade extremes many times. Ledger range-day MR (2026-10-18_range_day_mr) conditioned on the
REALISED choppy path — known only after the day starts — and used one entry; nothing used a range forecast known at 09:30,
scaled in, or stopped on daily P&L.

**Rule (quiet days only):** VWAP anchored 09:30 (typical price × volume). 10:00–15:30, a 1-min close ≥ VWAP + k·P → short at
the next open (unit 1; mirror for longs); in the scale variant a close ≥ VWAP + 2k·P adds unit 2 at the next open. Exit all
units at the next open after a close back through VWAP, or after a close beyond VWAP ± 3k·P (stop), or 15:55. Re-entry allowed,
≤ 4 episodes a day; stop for the day once realised day P&L ≤ −0.5·P. Cost 1.0 pt per unit.
**Grid:** k ∈ {0.15, 0.25} × scale {off, on} → 4 variants. Reported but NOT a variant: the same rule on mid / loud days.
Method and pass bar: 2026-11-02_blindspot_common.md.

## Result (2026-11-02, run once incl. holdout) — FAIL
Range forecast works (realised range/ATR on quiet / mid / loud thirds 0.85 / 0.99 / 1.24) but fading on quiet days loses:
IS every variant PF 0.78–0.79 (scale-in lifts WR to 62–66 % and LOWERS avg, −3.2 / −3.9 pts). WF 165 episodes/yr, WR 61.5 %,
−1.74 pts, PF 0.87, 5/13 years; eras −716 / −3,868 / +856; direction 18 %, random day 20 % (worse than random — fading is the
wrong side even on quiet days). Holdout 133, −10.76, PF 0.78. Mid / loud days (info) worse. Daily stop + scale-in only reshape
the loss. Scratch audit_space/t2.txt.
