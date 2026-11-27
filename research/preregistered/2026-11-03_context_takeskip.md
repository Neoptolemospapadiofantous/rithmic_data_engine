# 2026-11-03 — "context": the take/skip model on every leg of the plan, judged per trade AND on the account

Written BEFORE the new runs. Founder: "what about taking into account context" → "test all". The take/skip model (edge_lab meta, live
feature set: move gap on_rng on_pos on_break vwap room_pd pullback rng_sofar pret pibs prng vix vixc1 vixpct flow dow; each January a
model fit on EARLIER years only predicts the year's trades; take when > 0) already PASSED on gap_or_retest (+16.1 vs +10.5 pts/trade) and
was run per trade on pdm_mom, pdm_gap, weak_day_long, eu_close_cont (all FAIL a gate; files in the e2af19c1 session scratch).

## New runs
A. Per trade (edge_lab meta, same gates, same features) on the two legs never run: so_cascade (eval leg) and hw_gap_or_retest_rr075_s1
   (the funded leg). Output to a scratch --out; nothing loaded into Postgres.
B. On the ACCOUNT: book M (Lucid Flex 50K, eval 3 / funded 2 MNQ, prop_book_common / payout_levers_flex code, DLL fix in) with each leg's
   model filter switched on where the per-trade test PASSED, then with every leg filtered regardless of the per-trade verdict (to see
   whether the account likes it), vs book M unfiltered. Edge kept 100 / 50 %, 2019-24 and 2025-26, zero-edge control, quarter-block 90 %
   intervals where available.
C. "Bigger context" not in the live set (founder's wider meaning): weekly position (where the 09:30 open sits in the prior week's
   range, terciles) and the 20-session trend (close vs 20-session mean ± 0.5 ATR) as TAKE/SKIP filters on the gap retest and the 10:00 pair,
   rules fixed now: take only when the trade side agrees with the 20-session trend; separately, skip longs in the top tercile of the weekly
   range and shorts in the bottom tercile. Walk-forward not needed (no fitted parameters); judged 2011-24 + holdout.

## Bar (fixed now)
A: edge_lab meta's own gates (improves, random skip ≥ 95 %, shuffled labels ≥ 95 %, eras). B: a filter is ADOPTED for the account only if
at edge kept 50 % it raises P(paid ≤ 3 mo) or lowers never-paid by more than the interval, in both periods, without lowering EV.
C: a filter passes if taken-trades mean beats skipped by ≥ 2 SE on 2011-24, same sign in 2025-26, keeps ≥ 60 % of trades.

## Results (appended after the runs)
Run 2026-11-03 ~09:10 ET. Outputs: scratch ctx/reports/*__meta_live.md (A), research/programs/out/context_account.txt (B),
research/programs/out/context_bigger.txt (C).

**A — per trade, two new legs: both FAIL.** so_cascade: taken 1,136 of 1,917, +7.09 vs +5.70 pts/trade, PF 1.25 vs 1.23, but random
skip 77 % and shuffled labels 81 % (need 95 %). Funded gap retest 0.75R: taken 538 of 769, +6.08 vs +6.26 — no improvement (random skip 35 %).
Full per-trade picture: only gap_or_retest PASSES; pdm_mom keeps PF 2.78 vs 2.02 on 96 of 151 trades but makes fewer total points
(fails "improves"), pdm_gap fails shuffled labels, weak_day_long / eu_close_cont fail random skip.

**B — on the account: NOT ADOPTED.** Book M, Lucid Flex 50K, 3/2, edge kept 50 % (≤3 mo / never / EV):
| version | 2019-24 | 2025-26 |
|---|---|---|
| no filter | 35 / 34 / +461 | 47 / 24 / +405 |
| eval legs filtered | 29 / 33 / +212 | 47 / 18 / +439 |
| funded filtered by the passing gap-retest model | 34 / 29 / +646 | 44 / 38 / −2 |
| everything filtered | 32 / 26 / +741 | 44 / 32 / +89 |
Every filter helps in one period and hurts in the other. Part of the 2019-24 gain is mechanical: the zero-edge control also cuts never-paid
64 → 39 % when everything is filtered (fewer trades → fewer blow-ups).

**C — bigger context: 0 of 10 PASS.** Trading only with the 20-session trend, or not chasing (skip longs in the top third / shorts in
the bottom third of last week's range), on gap_or_retest, pdm_gap, pdm_mom, m1_10am_all and the funded leg: the largest difference is
+9.2 ± 9.5 pts (pdm_gap, not chasing); several flip sign in the holdout. The opening-move trades do not care where the week or the month is.

Verdict: context already works where it was proven (the gap retest take/skip model, in the live configs); extending it to the other legs or
to the weekly/monthly picture does not help, per trade or on the account.
