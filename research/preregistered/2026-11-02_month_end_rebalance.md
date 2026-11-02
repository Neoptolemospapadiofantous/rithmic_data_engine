# 2026-11-02 — Month-end rebalancing against the month's equity move (new family)

Written BEFORE the run (lane: genuinely new families; founder wants higher win rate / P&L than the 10:00 pair).

**Why (who is forced):** balanced funds, pensions and target-date funds hold fixed stock/bond weights and rebalance on the
CALENDAR at month end (Harvey, Mazzoleni & Melone 2025, "The Unintended Consequences of Rebalancing"). After equities have
risen in the month they must SELL equities in the last days; after a fall they must BUY. The trade size is known from the
month-to-date move and the timing from the calendar, so the flow is predictable and front-runnable.
Not in the ledger: "last trading day" / "turn of month" were tested as LONG drift (2026-11-01_calendar_time_anomalies); the
direction here is set by the month-to-date move (`mtd`), never tested as a rule.

**Rule (`me_rebal`)**: on days with `tdleft <= L` (trading days left in the month after today) and `|mtd| > m`, trade
`-sign(mtd)` at time T, stop 0.4 ATR, target rr (0 = hold), flat 15:55.
Grid: L ∈ {0, 2} (last day / last 3 days), m ∈ {0, 0.02}, T ∈ {09:35, 13:00}, rr ∈ {0, 1} → **16 variants**.
Data: NQ 1m 2010-07 → 2024-12 (edge_lab walk-forward), ES confirm; holdout 2025-01 → 2026-10 looked at once for the
walk-forward's final variant.

**PASS bar (lane bar):** walk-forward net pts/trade > 0 with win ≥ 55 % or PF ≥ 1.4, ≥ 20 trades/yr, ≥ 70 % of years positive,
random-direction and random-DAY control ≥ 95 % (the same-day random-time twin is not used — known look-ahead), holdout net > 0
on ≥ 30 trades. Real cost (1.0 pt NQ round trip, points not rescaled).

## Result (2026-11-02, build-exp/edge_lab, 16 variants) — FAIL at walk-forward
22.1 trades/yr, win 45 %, −0.46 pts/trade net, PF 0.98, 4/14 years positive (worst 2021 −527 pts); random direction 50 %,
random day 74 %; ES −7 pts. Screen best (last 3 days, 09:35, hold) +6.26 t 1.7 — not stable. Holdout not opened. Reports + trade lists: session scratchpad newfam/out/reports/ (specs newfam/specs/).
