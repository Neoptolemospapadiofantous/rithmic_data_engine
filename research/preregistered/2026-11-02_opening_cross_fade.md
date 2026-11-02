# 2026-11-02 — Opening-cross first-minute fade (new family)

Written BEFORE the run.

**Why (who is forced):** market-on-open orders (index funds, fund flows, overnight-decided rebalances) must execute in the
09:30 Nasdaq / NYSE opening cross regardless of price; the futures' 09:30 minute carries that one-sided imbalance and the
index arbitrage that transmits it. Once the cross prints, the forced buyers / sellers are done and liquidity providers revert
the overshoot within minutes.
Not in the ledger: opening tests are ORB 5/15 breaks and fades, strong open, noise band, 5-min first candle follow (Zarattini) —
nothing fades the FIRST MINUTE on a 10–15 minute horizon.

**Rule (`oc_fade`)**: at 09:31 (first completed 1m bar = the cross minute) if |cl(1,1) − at(9,30)| ≥ k·ATR trade
`-sign(cl(1,1) − at(9,30))`, stop s·ATR, target rr, max_bars 15 (flat 09:46 at the latest).
Grid: k ∈ {0.05, 0.1}, s ∈ {0.1, 0.2}, rr ∈ {0.5, 1} → **8 variants**.

PASS bar: lane bar (see 2026-11-02_month_end_rebalance.md).

## Result (2026-11-02, 8 variants) — FAIL at controls (screen ≈ 0)
Every variant ≤ +0.05 pts/trade in-sample (the 0.5R forms win 63-65 % and still lose). WF 15.9/yr, win 58 %, +1.19, PF 1.11,
5/11 years; direction 81 %, random day 78 %; 1 bar late −201. The first-minute imbalance is not reverted enough to pay 1 pt. Reports + trade lists: session scratchpad newfam/out/reports/ (specs newfam/specs/).
