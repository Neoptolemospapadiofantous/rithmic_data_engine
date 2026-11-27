# 2026-11-03 — fill-toxicity model for the Lighter market maker (founder "start all three", idea 1)
Written BEFORE any per-fill row was produced or any model was fitted. Research only: in-sample archive, no holdout, no orders.

## Question
Our maker fills are adverse (10 s markout ≈ −1 bps; mm_lab net −1.94 bps/fill on the frozen setting). Can the state known while an
order is resting predict which fills will have a negative markout, well enough that pulling the side when the model says "toxic"
improves the net, after paying for the good fills the pull also loses?

## Data (fixed)
- Venue lighter, frozen setting (data/mm_gates/params_lighter.json), size $14, the mm_lab standard execution (NoCross fills,
  pessimistic queue, place 145 / cancel 445 ms, Lighter Standard rate limit shared by the 16 coins).
- Markets: AVAX OP CRV BNB ZRO ETHFI AAVE TIA ENA DOT HBAR XLM UNI SUI DOGE ONDO.
- Window: the in-sample period only, 2026-10-26 00:00 → 2026-10-30 00:00 UTC (the frozen epoch-3 boundary; 25 Oct excluded).
  4 UTC days. The holdout is not read.
- One row per resting fill of the baseline run (new tool build-exp/mm_toxicity dump, which reuses mm_lab's simulator, frame and
  fill_study's row logic). Fills less than 60 s before a day's end are dropped (no markout past the window).
- Decision time = fill time − 445 ms (Lighter cancel latency): the latest moment a pull could still have removed the order.
  Every feature is read from mm_lab's causal frame at the last venue event ≤ decision time.
- Features (signed ones multiplied by the fill's side, +1 = our bid filled): book_imbalance, book_imbalance5, spread_ticks,
  spread_bps, trade_flow_imbalance@1000/@5000/@10000, trades_per_min@10000/@60000, realized_vol_bps@10000/@60000,
  mid_move_bps@1000/@5000/@30000, hl_basis_bps, cross_venue_lead_bps@500/@1000, ext_basis_bps, ext_lead_bps@500/@1000,
  bn_basis_bps, bn_lead_bps@500/@1000, time_of_day_utc, our inventory (signed units × side, from our own earlier fills ≤ decision
  time) and seconds since our previous fill (≤ decision time).
- Label: y = side-signed 10 s markout in bps (mid at fill + 10 s vs fill price; it includes the half-spread we captured).
  toxic = y < 0. Also recorded: 1 s and 60 s markouts, $ notional.

## Model (fixed)
- meta.hpp gbm_fit (boosted depth-2 trees, defaults: 150 rounds, min_leaf 60, 10 bins, shrink 0.05), regression on y with the
  training labels clipped to the training set's 1st / 99th percentile. Ridge (meta.hpp ridge_fit, λ = 1/n) as cross-check.
- Pull rule: pull a fill when the predicted markout < 0. Never tuned.

## Splits (fixed)
1. Walk-forward by day: train 26 → test 27; train 26–27 → test 28; train 26–28 → test 29. Test sets pooled.
2. Unseen coins: coins sorted alphabetically, alternate into A / B; train on A test on B and train on B test on A (all 4 days),
   test sets pooled.

## Metrics, on the test fills
- AUC of (−prediction) for toxic.
- Baseline = keep every fill: total $ at 10 s = Σ usd·y/1e4, and bps/fill = Σ usd·y / Σ usd.
- Model: the same over the KEPT fills (a pulled fill contributes 0 $ — it also loses the good fills). Gain = model $ − baseline $.
- Controls at the model's own pull rate per test fold:
  (a) random pull, 200 seeds → gain distribution;
  (b) shuffled labels (y permuted within each training set), 20 seeds, same pull rule (pred < 0) → gain; its own pull rate
      is reported too.

## PASS (both splits must pass every item)
- AUC ≥ 0.55;
- model $ gain > the 95th percentile of the random-pull gains;
- model $ gain > the MAX of the 20 shuffled-label gains;
- model kept bps/fill > baseline bps/fill + 0.5.
Anything else = FAIL. Pulling nearly everything is caught by the random-pull control (it gains in proportion to the pull rate when
the mean fill is negative).

## Limits stated now
The offline test removes fills one by one; it ignores knock-on effects (queue position after a pull, inventory path, rate-limit budget,
the fact that a pulled quote re-enters at the back of the queue). Only mm_lab run (honest fills) settles that.

## Step 2 (only on an offline PASS)
If the model's split gain is concentrated in 1–3 features, express it as threshold rules (thresholds from the training days 26–28
only) in research/mm_ideas/2026-11-03_toxicity.json, `mm_lab check`, then `mm_lab run` → data/mm_lab/runs/tx1103 (in-sample judge,
alpha-spent registry). No --holdout. On an offline FAIL, no mm_lab run (it would only spend alpha).

## Results (appended after the run)
**FAIL on both splits — no mm_lab run (per step 2).** Report `data/mm_tox/report_1103.json`, rows `data/mm_tox/fills_lighter_1026_1029.csv`.

Dataset: 4,263 resting fills, 40 coin-days. Only 10 of the 16 coins have in-sample data: ZRO, TIA, ENA, HBAR, SUI and DOGE start
recording on 30 Oct, which is inside the holdout. Mean 10 s markout −0.77 bps; 49 % of fills toxic.

| split | AUC gbm / ridge | base $10s (bps/fill) | model $10s (kept bps) | pull rate | gain $ | random p95 | shuffled max |
|---|---|---|---|---|---|---|---|
| walk-forward (27, 28, 29 Oct) | 0.594 / 0.569 | −3.84 (−0.88) | −0.39 (−0.31) | 70 % | +3.45 | +3.01 | **+3.57** |
| unseen coins (A↔B) | 0.564 / 0.525 | −4.24 (−0.77) | −0.95 (−0.71) | 76 % | +3.29 | **+3.53** | **+3.52** |

Walk-forward passes AUC, random-pull and kept-bps but loses to the shuffled-label control. Unseen coins fails three of the four
checks. What the numbers say:
- The ranking is real but weak. Walk-forward deciles run from −3.1 bps (most toxic) to −0.2 bps (least), roughly monotonic.
- **No decile is positive.** Even the fills the model likes best lose at 10 s. So pulling cannot turn the maker profitable; it can
  only shrink a loss by trading less. That is why the "predicted < 0" rule pulls 70–76 % of fills, and why shuffled labels match it:
  a model trained on noise also predicts the negative mean and pulls about as much.
- On unseen coins the top decile is −1.5 bps: the features do not carry over between coins.
- GBM gain is spread across features: mid_move@1s 14 %, realized_vol@60s 10 %, spread_ticks 9 %, mid_move@30s 9 %, spread_bps 7 %.
  No 1–3-feature rule captures it, so there is nothing to write as an mm_lab idea.
This agrees with mm_rl (2026-10-28: state carries nothing beyond the action set) and mm_fairlab (R² ~1.5 %). The loss sits in every
state, not in a predictable subset of states.
