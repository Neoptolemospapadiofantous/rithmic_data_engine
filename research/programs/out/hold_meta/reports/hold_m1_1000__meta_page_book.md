# Feature study on Hold the 10:00 momentum to the close (ATR stop, break-even) (`hold_m1_1000__meta_page_book`)

Pre-registered 2026-10-18 (research/preregistered/2026-10-18_feature_study.md). Step 1 = the meta walk-forward on all 36 features; step 2 = permutation importance (20 seeds, within-year permutation, drop in out-of-sample net per tested signal) on the
real-label models and on a shuffled-label model; a feature works if it helps in ≥ 2 of 3 eras and more than on shuffled labels; step 3 = refits on the
features that work and on the top 8. The verdict is the refit on the features that work.

## Step 2 — what works

| feature | importance (pts / signal) | 2010–18 | 2019–22 | 2023–26 | on shuffled labels | works |
|---|---|---|---|---|---|---|
| trend50 | +0.550 | +0.000 | -1.104 | +1.699 | +0.721 | no |
| on_pos | +0.352 | +0.000 | -1.254 | +1.468 | -0.102 | no |
| room_pd | +0.290 | +0.000 | +0.353 | +0.247 | -0.069 | **yes** |
| on_rng | +0.056 | +0.000 | -0.664 | +0.557 | -0.765 | no |
| rng_sofar | +0.018 | +0.000 | -0.279 | +0.225 | +0.262 | no |
| flow15 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | no |
| event | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | no |
| qimb5 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | no |
| check | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | no |
| cxl5 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | no |
| flow | +0.000 | +0.000 | +0.000 | +0.000 | +1.763 | no |
| ema_touches | +0.000 | +0.000 | +0.000 | +0.000 | -0.062 | no |
| struct | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | no |
| choch_against | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | no |
| ema_dist | -0.002 | +0.000 | -0.006 | +0.000 | -0.942 | no |
| vixpct | -0.026 | +0.000 | -0.279 | +0.150 | +2.023 | no |
| pullback | -0.028 | +0.000 | -0.003 | -0.045 | +0.770 | no |
| move | -0.041 | +0.000 | +0.004 | -0.071 | +3.192 | no |
| vix | -0.083 | +0.000 | +0.000 | -0.141 | +0.407 | no |
| bos_age | -0.460 | +0.000 | -1.894 | +0.536 | -0.071 | no |
| on_break | -0.607 | +0.000 | -0.604 | -0.610 | -0.122 | no |
| zone_score | -0.692 | +0.000 | -0.419 | -0.882 | +0.000 | no |
| gap | -0.749 | +0.000 | +0.789 | -1.818 | +1.168 | no |
| pibs | -1.235 | +0.000 | -2.150 | -0.598 | +2.440 | no |
| sd_pos | -1.319 | +0.000 | -3.379 | +0.112 | +1.716 | no |
| or15_pos | -1.514 | +0.000 | -0.721 | -2.065 | -0.217 | no |
| vixc1 | -1.525 | +0.000 | -3.931 | +0.147 | +0.528 | no |
| es_move | -1.596 | +0.000 | -3.320 | -0.397 | +2.014 | no |
| vwap | -1.745 | +0.000 | -2.509 | -1.214 | +0.321 | no |
| pret | -1.816 | +0.000 | -1.702 | -1.895 | +0.583 | no |
| er45 | -2.078 | +0.000 | -3.028 | -1.418 | +0.826 | no |
| or15_w | -2.079 | +0.000 | -0.854 | -2.931 | +1.356 | no |
| acr60 | -2.156 | +0.000 | -2.675 | -1.796 | +0.473 | no |
| prng | -2.515 | +0.000 | -2.455 | -2.556 | +1.340 | no |
| reg_score | -2.710 | +0.000 | -3.322 | -2.285 | +0.050 | no |
| dow | -3.314 | +0.000 | -1.761 | -4.393 | +0.092 | no |

Features that work: room_pd
Top 8 by importance: on_rng, on_pos, room_pd, rng_sofar, trend50, event, flow15, qimb5

## Verdict: **FAIL — fewer than 2 features work**

| model | taken / signals | net pts/trade | base | verdict |
|---|---|---|---|---|
| all features | 164 / 239 | +30.10 | +34.18 | FAIL at IMPROVES |
| top 8 | 174 / 239 | +35.09 | +34.18 | FAIL at RANDOM SKIP |

---

# Meta-label (take / skip) + the ORB page's reads with flow / order-book inputs on Hold the 10:00 momentum to the close (ATR stop, break-even) (`hold_m1_1000__meta_page_book`)

The base trades are the idea's walk-forward trades. For every year from the 4th on, a model trained only on
EARLIER years predicts each signal's result in R from the context at the signal; the signal is taken when the
prediction is > 0 (fixed in advance). Primary model: boosted depth-2 trees (150 rounds, shrink 0.05, ≥60 trades a
leaf); cross-check: ridge regression. A skipped signal skips the day (the later checks are not re-run).

## Verdict: **FAIL at IMPROVES**

| gate | result |
|---|---|
| 1 Improves | FAIL — taken 164 of 239: +30.10 vs +34.18 pts/trade, PF 2.09 vs 2.32 |
| 2 Random skip | FAIL — beats skipping the same number per year at random in 18.5% of 1000 seeds (need 95%); random mean +5699 pts vs +4937 |
| 3 Shuffled labels | FAIL — beats the same model trained on shuffled results in 14% of 100 seeds (need 95%); shuffled mean +5929 pts |
| 4 Robustness | FAIL — better per trade in 1/2 eras (latest: yes); ridge cross-check +35.18 vs base +34.18 |
| 5 Prop fit | FAIL — best break-even eval fee $4032 vs base $61589 (need above both base and $150) |

## Out-of-sample 2020–2026 (NQ, real cost 1.00 pts)

| | trades | net pts/trade | $/NQ/trade | PF | win | net pts | max drawdown pts |
|---|---|---|---|---|---|---|---|
| base (every signal) | 239 | +34.18 | $684 | 2.32 | 40% | +8168 | 483 |
| meta trees (take if > 0) | 164 | +30.10 | $602 | 2.09 | 38% | +4937 | 496 |
| meta ridge (cross-check) | 178 | +35.18 | $704 | 2.28 | 39% | +6262 | 639 |

## Per year

| year | base n | base net pts | meta n | meta net pts |
|---|---|---|---|---|
| 2020 | 27 | +733 | 15 | +308 |
| 2021 | 32 | +1344 | 22 | +578 |
| 2022 | 39 | +1035 | 29 | +391 |
| 2023 | 27 | +1311 | 19 | +517 |
| 2024 | 40 | +762 | 25 | +928 |
| 2025 | 37 | +1240 | 26 | +1033 |
| 2026 | 37 | +1742 | 28 | +1182 |

## Eras (net pts/trade)

| era | base | meta |
|---|---|---|
| 2010-18 | — | — |
| 2019-22 | +31.77 (n 98) | +19.36 (n 66) |
| 2023-26 | +35.85 (n 141) | +37.34 (n 98) |

## Prediction quintiles (out of sample, lowest → highest prediction)

| quintile | trades | net pts/trade | win |
|---|---|---|---|
| 1 | 47 | +36.68 | 45% |
| 2 | 48 | +33.61 | 33% |
| 3 | 48 | +5.52 | 35% |
| 4 | 48 | +53.87 | 44% |
| 5 | 48 | +41.26 | 42% |

## What the model leans on (split gain, model fit on all years — description only)

| feature | share |
|---|---|
| on_pos | 17.0% |
| or15_w | 7.4% |
| vixc1 | 5.9% |
| reg_score | 5.8% |
| vixpct | 5.3% |
| on_rng | 5.3% |
| er45 | 5.0% |
| vwap | 4.8% |
| pret | 4.6% |
| rng_sofar | 4.6% |

## Prop (select_daily_50k, MNQ at 1.50 pts)

| trades | MNQ | evals | passed | payouts | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|
| base | 2 | 2 | 1 | 33 | 3543 | 11788 |
| base | 4 | 1 | 1 | 53 | 8017 | 53350 |
| base | 6 | 1 | 1 | 57 | 9255 | 61589 |
| meta | 2 | 3 | 2 | 13 | 1157 | 2538 |
| meta | 4 | 5 | 2 | 22 | 3064 | 4032 |
| meta | 6 | 8 | 4 | 16 | 2533 | 2083 |

_edge_lab meta run in 2.0 s_

---

# Refit on the top 8 on Hold the 10:00 momentum to the close (ATR stop, break-even) (`hold_m1_1000__meta_page_book_top8`)

The base trades are the idea's walk-forward trades. For every year from the 4th on, a model trained only on
EARLIER years predicts each signal's result in R from the context at the signal; the signal is taken when the
prediction is > 0 (fixed in advance). Primary model: boosted depth-2 trees (150 rounds, shrink 0.05, ≥60 trades a
leaf); cross-check: ridge regression. A skipped signal skips the day (the later checks are not re-run).

## Verdict: **FAIL at RANDOM SKIP**

| gate | result |
|---|---|
| 1 Improves | pass — taken 174 of 239: +35.09 vs +34.18 pts/trade, PF 2.39 vs 2.32 |
| 2 Random skip | FAIL — beats skipping the same number per year at random in 54.7% of 1000 seeds (need 95%); random mean +5972 pts vs +6105 |
| 3 Shuffled labels | FAIL — beats the same model trained on shuffled results in 50% of 100 seeds (need 95%); shuffled mean +6027 pts |
| 4 Robustness | FAIL — better per trade in 1/2 eras (latest: yes); ridge cross-check +38.30 vs base +34.18 |
| 5 Prop fit | FAIL — best break-even eval fee $20719 vs base $61589 (need above both base and $150) |

## Out-of-sample 2020–2026 (NQ, real cost 1.00 pts)

| | trades | net pts/trade | $/NQ/trade | PF | win | net pts | max drawdown pts |
|---|---|---|---|---|---|---|---|
| base (every signal) | 239 | +34.18 | $684 | 2.32 | 40% | +8168 | 483 |
| meta trees (take if > 0) | 174 | +35.09 | $702 | 2.39 | 41% | +6105 | 687 |
| meta ridge (cross-check) | 215 | +38.30 | $766 | 2.50 | 41% | +8234 | 288 |

## Per year

| year | base n | base net pts | meta n | meta net pts |
|---|---|---|---|---|
| 2020 | 27 | +733 | 18 | +570 |
| 2021 | 32 | +1344 | 21 | +625 |
| 2022 | 39 | +1035 | 30 | +187 |
| 2023 | 27 | +1311 | 19 | +965 |
| 2024 | 40 | +762 | 28 | +956 |
| 2025 | 37 | +1240 | 27 | +1220 |
| 2026 | 37 | +1742 | 31 | +1582 |

## Eras (net pts/trade)

| era | base | meta |
|---|---|---|
| 2010-18 | — | — |
| 2019-22 | +31.77 (n 98) | +20.03 (n 69) |
| 2023-26 | +35.85 (n 141) | +44.98 (n 105) |

## Prediction quintiles (out of sample, lowest → highest prediction)

| quintile | trades | net pts/trade | win |
|---|---|---|---|
| 1 | 47 | +43.92 | 45% |
| 2 | 48 | +25.37 | 33% |
| 3 | 48 | +33.26 | 46% |
| 4 | 48 | +18.84 | 35% |
| 5 | 48 | +49.69 | 40% |

## What the model leans on (split gain, model fit on all years — description only)

| feature | share |
|---|---|
| on_pos | 29.1% |
| rng_sofar | 23.4% |
| on_rng | 20.2% |
| flow15 | 10.6% |
| trend50 | 8.7% |
| room_pd | 4.8% |
| qimb5 | 3.2% |
| event | 0.0% |

## Prop (select_daily_50k, MNQ at 1.50 pts)

| trades | MNQ | evals | passed | payouts | paid $/yr | break-even fee |
|---|---|---|---|---|---|---|
| base | 2 | 2 | 1 | 33 | 3543 | 11788 |
| base | 4 | 1 | 1 | 53 | 8017 | 53350 |
| base | 6 | 1 | 1 | 57 | 9255 | 61589 |
| meta | 2 | 2 | 1 | 23 | 2329 | 7750 |
| meta | 4 | 5 | 2 | 28 | 4437 | 5906 |
| meta | 6 | 2 | 2 | 36 | 6227 | 20719 |

_edge_lab meta run in 2.4 s_
