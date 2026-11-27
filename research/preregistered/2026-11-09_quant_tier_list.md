# Quant-model tier list on NQ (2026-11-09, founder: "test these" + a tier-list image)

Models in the image: Markov chains, Bachelier, Black-Scholes, Heston/SABR, Transformers, Linear regression (S);
ARCH/GARCH, PCA (A); MA/AR, Kalman filters, autoencoders (B); HMM, VAEs/GANs (C); trees, Nelson-Siegel (D).

Each model is tested at the job it is actually for. Written BEFORE any result was seen.

## Data and costs
NQ RTH 1-minute bars (edge_lab cache, 2010-07 → today; no data 2026-03-20 … 09-18). Cost $5 per contract round trip = 0.25 NQ pt.
Walk-forward: each test year 2015 … 2026 is predicted by a model fit ONLY on earlier years (expanding window). No tuning on test years.

## Test A — intraday direction (Markov, linear regression, MA/AR, Kalman, PCA, HMM, trees, autoencoder, VAE, transformer)
Decision points every 15 min 09:45 → 15:00 (22 per day). Horizon 30 min. Each model gives a score; trade the sign, 1 NQ, exit at +30 min close, cost 0.25 pt.
Baselines: move-since-open sign (the 2026-11-09 bias study's winner), and the same model fit on day-shuffled labels (null).
PASS (all): net pts/trade > 0 in 2015-19 AND 2020-26; t ≥ 3 over 2015-26; AUC > shuffled-null 95th pct; net beats the move-since-open baseline.
Also report the top-decile confidence subset (threshold = 90th pct of |score| on the training years).

## Test B — volatility forecast (ARCH/GARCH, Heston, Kalman, linear regression HAR, trees, EWMA)
Target: next RTH session's realized variance (sum of squared 1-min log returns). Forecast made at the prior session's close.
Score: out-of-sample QLIKE and R² of log RV vs the naive forecasts (yesterday's RV, ATR14²). PASS: QLIKE lower than BOTH naives in
2015-19 AND 2020-26, Diebold-Mariano t ≥ 2 vs the better naive. Heston = CIR mean reversion of variance (E[v_h] = θ + (v−θ)e^{−κh}), fit by MLE-free regression.

## Test C — Bachelier vs Black-Scholes vs Heston as price-distribution models (no option prices exist locally, so no mispricing test)
At 10:00, 11:00, 12:00, 13:00: P(touch +a before 15:55) and P(close beyond ±a) for a = 0.25, 0.5, 1.0 × forecast σ to the close.
Bachelier: arithmetic BM, σ from the HAR forecast. Black-Scholes: lognormal, same σ. Heston: simulated with κ, θ, ξ, ρ fit on earlier years.
Score: Brier score and calibration gap (model prob − hit rate). PASS for a model = smallest Brier in both periods. An EDGE would be a
calibration gap ≥ 5 pp that is stable in both periods (a payoff skew you could sell with targets/stops) — reported, not assumed.
SABR is an option-smile interpolator: untestable without option quotes — stated, not faked.

## Test D — Nelson-Siegel on the US Treasury curve (FRED DGS1MO … DGS30)
Diebold-Li NS (λ = 0.0609 per month) fit daily → level, slope, curvature and their 1-day changes. Predict next RTH session NQ return
(open → close) by OLS walk-forward; trade the sign 1 NQ, cost 0.25 pt. PASS = Test A's gates on daily trades (t ≥ 2 here, ~3k trades max).

## GANs
A GAN generates synthetic paths; it has no forecast of its own. Tested only as data augmentation is out of scope; reported as not testable as a signal.
