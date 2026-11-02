# 2026-11-02 — Which bot-friendly Rithmic EVALUATION product fails least for our NQ bot? (founder: ~60 % of evaluation attempts fail on the 25K)

Written BEFORE any product in this study is simulated. Follows 2026-11-02_firm_comparison.md (same trades, same simulator
conventions); that study ranked by speed to first payout, this one ranks by the evaluation FAIL rate.

## Why
On the current 25K ($1,500 target vs $1,000 EOD trailing drawdown, $600 DLL) a no-edge strategy passes ≈ DD / (DD + target) = 40 %.
Our edge per trade is thin, so the target-to-drawdown ratio (and the drawdown type) should drive the fail rate more than the size
does. The question is which products give the best odds per attempt while still paying reasonably fast.

## Universe
Firms that support Rithmic, ALLOW automated trading, allow NQ/MNQ. Excluded: Apex (founder), Take Profit Trader, Phidias,
Alpha Futures, Top One Futures (bots banned), MFFU, Topstep, FundedNext Futures (no Rithmic). Every evaluation product and size
found on the web on 2026-11-02 (rules + source + date in the session's scratch notes; unverified rules marked U), encoded in
scratch `lowfail/products.py` and FROZEN before the first simulation run. Instant/direct-funded products are out of scope (no
evaluation to fail).

## Trades (fixed)
Evaluation: the founder's plan — 10:00 pair (path_dir) + opening drive (cascade 3R) + weak-day hold, one position at a time
(engine replay e2e_eval.csv, 2020-26; research twins 2011-19). Funded: the plan's funded leg, gap retest 0.75R
(gor075_s35 walk-forward trades, 2014-03 → 2026-03, scaled to ATR 307, 3.5 pts round-trip cost, as in scratch lucid50.py).
Simulator = scratch firms2/sim.py unchanged (EOD / intraday / static drawdown, lock, DLL stop-the-day or fail, eval consistency,
min days, contract cap, funded payout gates, splits, monthly re-bill, activation fee; re-buy after a failure until 12 months).

## Size grid (pre-declared)
Eval: e ∈ {1, 2, 3, 4, 5, 6} MNQ per leg (all legs equal) at 25K; funded gap retest f ∈ {1, 2, 3} MNQ at 25K.
Other sizes scale both by m = 0.5 (10K), 2 (50K), 3 (100K), 4.5 (150K), 6 (200K+), rounded (min 1), capped at the product's
max contracts (1 NQ = 10 MNQ).

## Selection rule (on 2011-2019 research twins only)
- e: the cell with the highest share of start dates that PASS the evaluation within 63 sessions (3 months) per attempt; cells within
  2 pp are tied → higher pass rate within 12 months → smaller size.
- f (given e): the highest share of chain start dates (2014-01 → 2018-12) paid within 63 sessions; ties within 2 pp → higher net $/yr.

## Judged (2020-01 → 2025-03 start dates, so the 12-month window ends before the funded data does)
Per product at the chosen cell: evaluation PASS / FAIL / still-open within 12 months per attempt, median sessions to pass (passes),
expected fees per pass = (mean fees per attempt incl. monthly re-bills) / pass rate + activation; pure-luck pass DD/(DD+target) and a
zero-edge twin (each leg's mean net removed from its engine trades, same shapes); then the full chain with re-buys: median first
payout, % paid ≤ 3 months, net $/yr after fees and splits. **Rank by the judged evaluation FAIL rate**; recommend from the products
that also reach a median first payout ≤ 3 months and net/yr ≥ the baseline (Tradeify Growth 25K as encoded).

## What would change the answer
If no product fails materially less (≥ 10 pp) than the baseline while keeping its payout speed and net/yr, the answer is "stay".
A product that wins only on the selection years does not count.
