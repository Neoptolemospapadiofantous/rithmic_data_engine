# 2026-11-02 — Long-bond Treasury auction days (new family)

Written BEFORE the run.

**Why (who is forced):** primary dealers must absorb each coupon auction's supply. Bond prices are pushed down (yields up)
into the 13:00 ET auction and recover once the supply is placed (Lou, Yan & Zhang 2013, "Anticipated and Repeated Shocks in
Liquid Markets", RFS; Fleming & co. on auction cycles). NQ is the most duration-sensitive equity index, so the yield
concession and its 13:00 release should leave a footprint: weaker NQ into 13:00, stronger after. The 13:00 result is also a
scheduled information shock whose NQ reaction can drift (dealers re-hedge over the afternoon).
Not in the ledger: rates were tested only as yesterday's daily 10-year change (`y10c`, bond_shock_day, free_macro_filters);
auction days / 13:00 never.
Dates: fiscaldata.treasury.gov auctions_query, nominal (non-TIPS, non-FRN) 10-, 20- and 30-year original-term auctions with
a 13:00 close, 2010 → 2026 (482 days, 24–37 / yr), loaded as the `earn` flag through a scratch copy of the cache
(scratchpad newfam/cache_auct; repo cache untouched).

Three rules, all `earn == 1` (= auction day):
1. `auct_post_long` — long at T ∈ {13:05, 13:30}, stop {0.2, 0.35} ATR, rr {0, 1}, flat 15:55 → 8 variants.
2. `auct_react` — at 13:10, if |px − at(13,0)| ≥ k·ATR, k ∈ {0.05, 0.1}, go WITH the 13:00–13:10 reaction, stop {0.2, 0.35}
   ATR, rr {0, 1} → 8 variants.
3. `auct_pre_short` — short at 10:00, stop {0.2, 0.35} ATR, rr {0, 1}, flat 12:55 → 4 variants.
**20 variants.** The random-DAY control (same month, same time, a non-auction day mostly) is the test that auction days
matter; random direction tests that the sign matters.

PASS bar: as 2026-11-02_month_end_rebalance.md (lane bar). Holdout 2025-01 → 2026-10 once for each passer's final variant.

## Follow-up registered AFTER the first run (post-hoc — flagged as such)
`auct_post_long` came out NEGATIVE on every variant (−2.5 … −4.8 pts/trade, t −1.2 … −2.5; random-day control 4 %: auction
afternoons are WORSE than other afternoons). The mirror `auct_post_short` (short at 13:05 / 13:30, same 8 brackets) is run only
to report its in-sample numbers; it is a hypothesis born from the in-sample data, so the ONLY test that counts is the 2025-01 →
2026-10 holdout of the walk-forward's final variant (net > 0 on ≥ 30 trades and PF ≥ 1.2). Variants counted: 20 + 8.

## Results (2026-11-02; 20 + 8 variants + 1 holdout look) — all FAIL
- auct_post_long FAIL screen: every variant negative (−2.5 … −4.8), WF −6.23 PF 0.64, 10.4/yr, 2/13 years.
- auct_react FAIL controls: +3.52 PF 1.18 but 6.1/yr, win 43 %, dir 80 % / day 79 %, 2010-18 negative.
- auct_pre_short FAIL walk-forward: +0.24 PF 1.01, 2023-26 negative.
- auct_post_short (post-hoc) FAIL: WF +3.33 PF 1.19, 17.5/yr, win 45 %, 6/14 years, all of it 2019-22 (+12.97/trade; 2023-26
  −10.85); holdout 2025-01 → 2026-10 of the final variant (T 13:30, stop 0.2 ATR, 1R): 45 trades, −0.35 pts/trade, PF 0.99.
Auction days carry no NQ afternoon footprint outside the 2019-22 rate shock. Reports + trade lists: session scratchpad newfam/out/reports/ (specs newfam/specs/).
