# 2026-11-03 — NQ open interest (price × OI quadrant) as a bias for the opening trades and the week

Written BEFORE the run. Founder: "we should take into consideration open interest no?" (screenshots: BTC perps on Velo / aggregated OI).
NQ futures OI exists only end-of-day (CME) — no intraday OI as on crypto perps. Owned now: total E-mini NASDAQ-100 OI weekly (Tuesday) from
the CFTC report downloaded this morning (scratch cot/api.json, 1,064 weeks). Daily OI per contract (Databento `statistics`) is NOT owned.
Program `research/programs/open_interest.py`.

## Signal (known at use time: Tuesday data, published Friday → used Monday-Friday of the next week)
Weekly change Tue → Tue in NQ price (RTH close on/before each report date) and in total OI, each vs zero, skipping the 2 weeks around each
quarterly roll (OI collapses at expiry). Quadrants: price↑ OI↑ "new longs" → bias long; price↓ OI↑ "new shorts" → bias short;
price↑ OI↓ "short covering" → bias short (weak rally); price↓ OI↓ "long liquidation" → bias long (weak selloff).

## Tests
1. FILTER on the opening trades (walk-forward trade files: pdm_mom, pdm_gap, gap_or_retest, so_cascade; real cost 1.36 + 0.5 on stops at
   today's size): trades that AGREE with the week's bias vs trades that DISAGREE. PASS if agree − disagree ≥ 2 SE on 2011-24, same sign in
   2025-26, in ≥ 3 of 4 legs.
2. WEEKLY BIAS as a day trade: every RTH session of the week in the bias direction 09:30 → 15:55; excess over the long drift (as in
   cot_positioning) must be ≥ 2 SE, positive in 2011-18 and 2019-24 and the holdout.

## Results (appended after the run)
Run 2026-11-03 ~09:20 ET as written (out/open_interest.txt), and the same with the CONSOLIDATED NQ + MNQ open interest (CFTC code 20974+,
micros scaled by CME; out/open_interest_consolidated.txt) after the founder asked whether OI should be aggregated.

**FAIL on both.** 589 weeks with a bias (roll weeks skipped).
1. Filter on the opening trades — 0 of 4 legs pass: pdm_mom agree +17.4 vs disagree +2.1 pts (diff +15.3 ± 14.9, holdout +35.9 on 39
   trades) is the only same-sign leg; pdm_gap and gap_or_retest reverse in the holdout; so_cascade +6.1 ± 6.3, holdout −8.7.
   Consolidated: same picture (pdm_mom +11.1 ± 14.9).
2. Weekly bias as a day trade: excess over the long drift −0.4 / −3.4 / −6.3 pts per session (2011-18 / 2019-24 / holdout) — nothing.
Note on aggregation: unlike crypto perps (same coin on Binance, Bybit, OKX, Hyperliquid … — the screenshots aggregate them), NQ futures
trade on ONE exchange (CME), so its OI is already complete; the only aggregation is NQ + MNQ, done above. Daily OI (Databento `statistics`,
cheap, not owned) would allow a daily version; weekly OI says nothing about the next week's day trades.
