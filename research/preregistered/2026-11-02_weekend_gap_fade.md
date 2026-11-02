# 2026-11-02 — Sunday-open weekend gap fade (new family)

Written BEFORE the run.

**Why (who is forced):** weekend news is first priced at the Sunday 18:00 ET reopen in the thinnest book of the week; the
first prints are stop / risk-off market orders from accounts that could not act for 49 hours, met by few liquidity providers,
so the reopen overshoots and liquidity providers are paid to fade it through the Asia and London sessions as depth returns.
Not in the ledger: the only weekend tests were BTC's weekend move as a predictor (2026-10-16_owned_data_ideas) and Vest
weekend holds; gap fills were tested only for the 09:30 RTH gap.

**Rule (`wknd_gap_fade`)**: Monday trading day (`dow == 1`), check at 18:05 ET Sunday: if |px − pc| ≥ k·ATR (pc = Friday's
RTH close) trade `-sign(px − pc)`, stop s·ATR, target rr (0 = hold), flat 09:25 Monday.
Grid: k ∈ {0.1, 0.25}, s ∈ {0.25, 0.5}, rr ∈ {0, 1} → **8 variants**. min_trades 60 (≈ weekly signal).

PASS bar: lane bar (see 2026-11-02_month_end_rebalance.md). Real cost 1.0 pt (overnight spread is wider — a pass must survive
cost × 1.5 in the robustness table to be credible).

## Result (2026-11-02, 8 variants) — FAIL at controls
WF 197 trades (11.9/yr), win 47 %, +3.33 pts/trade, PF 1.19, t 0.8, 7/13 years (worst 2020 −220); random direction 92 %,
random day 83 %; entry 1 bar late −95, ES −168. Below 20 trades/yr anyway. Holdout not opened. Reports + trade lists: session scratchpad newfam/out/reports/ (specs newfam/specs/).
