# One combined wide-day score on the flags (pre-registered 2026-11-28, before any run)

Founder 2026-11-28: "test the combined wide-day score on flags" — after the founder pointed at the near-doubles (flags on short-gamma days
+0.83 vs +0.28 R in 2020-26) and I proposed one score instead of judging each ruler alone.
Known before the run: flags after a low-volatility day earn less in every period (2026-11-11 flag_vol_sizing, trade level; the account
version did not convert); flags × short gamma +0.51 / +0.83 / +0.71 vs +0.33 / +0.28 / +0.46 R, P1 p 0.40 (2026-11-28 dealer_gamma_trades);
flags after a turbulent session better in 2020-26 only (2026-11-27). Expected: the score separates in 2020-26; 2010-19 is the risk.

## Score, known at 09:00 ET of session D — no fitting, nothing estimated on outcomes
Four inputs, each turned into its percentile among the prior 250 sessions (at least 120; ties = mid-rank):
  a. yesterday's realised volatility: root of the sum of squared 1-minute log returns 09:30 → 15:59 of D−1
  b. the mean of a over D−5 … D−1
  c. VIX9D close of D−1 (Cboe, data/regime/VIX9D_History.csv; from 2011-01)
  d. −NET dealer gamma of D (dealer_gamma_trades.py's measure: quarterly NQ.OPT, all expiries of the front future)
SCORE = mean of the available percentiles, at least 3 of 4 (else unknown). High = a wide day expected.

## List and periods
The deployed arm F flags (out/flags_abkcfg_trades_filled.csv), R = (pts − 0.25) / risk — as 2026-11-28_dealer_gamma_trades.
P1 2010-19, P2 2020-26, L2 2024-11-06 →.

## Primary read (one read, no Holm)
Kept = SCORE in the top third of its own prior 250 sessions (rolling 66.7th percentile of SCORE, at least 120) vs the rest.
PASS needs all: ≥ 30 kept and ≥ 30 rest in P1 and P2; kept − rest > 0 in P1, P2 and L2; P1 random-drop p ≤ 0.05 (3,000 draws, seed
20261128); P2 p ≤ 0.10. Else FAIL.

## Printed without a verdict
- Terciles of SCORE (low / middle / high) per period: trades, R, win %.
- Each input alone, same top-third read (a, b, c, d) — does the combination beat its best part?
- The skip rule "skip the bottom third": R a year and the worst run of R (cumulative drawdown in R) vs all flags, per period.
No rule or book change from this run; a pass would be a candidate for an account-level test (Lucid Pro pipeline), not a deployment.

Program research/programs/flags_wide_day_score.py → out/flags_wide_day_score.txt. One run.
