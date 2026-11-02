# Strong-close continuation and early gap-and-go, wide stop + small target (2026-11-01, fixed before the run)

Founder: "find more high WR trades" (keep mining NQ). NQ 1m 2010-07 → 2024-12, 2025-26 sealed, ES confirm, readiness v1, live cost.
1. sc_continue — yesterday's IBS ≥ 0.8 with close-to-close ≥ +0.5 / +1.0 ATR → long at 09:30 (mirror short); stop 0.5 / 0.75 ATR,
   target 0.15 / 0.25 ATR.
2. gap_go_early — |gap| ≥ 0.3 / 0.5 ATR and the 09:35 price beyond the open on the gap side → follow at 09:35; stop 0.3 / 0.5 ATR,
   target 0.1 / 0.2 ATR.
16 variants; nothing tuned after the run.

## Results (appended after the run)
Both FAIL. sc_continue: win 70 % but PF 0.87, t −1.2, live-cost PF 0.66 (fails even the screen). gap_go_early: win 73 % (2025-26
83 %), PF 1.07, t 0.6, live-cost PF 0.81 — beats random direction by a hair (99 %) but the edge is ~0 after cost.
