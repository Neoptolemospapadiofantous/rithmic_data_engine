# Two-state hidden Markov regime as a filter on the current trades (pre-registered 2026-11-27, before any run)

Founder 2026-11-27: "read this too https://developers.lseg.com/en/article-catalog/article/market-regime-detection" → "test the hmm regime filter".
The article (LSEG, 2023): a 2-state Gaussian HMM on the log return of a 7-day moving average of S&P 500 futures daily closes, long in the
"normal" state and short in the "crash / high-volatility" state; no costs, charts only, settings picked by trial. Its rule is a daily
always-in swing — not tradable flat-by-close. Tested here: its STATE as a filter and as a side on the trades we already run.
Expected from the ledger: FAIL (daily regime reads, the day-type Markov chain and the bias model all failed).

## The regime (no look-ahead)
NQ daily closes (last 1-minute bar at or before 16:00 ET, hole-filled cache, 2010-07 → 2026-11-05). x[t] = ln(MA7[t] / MA7[t−1]).
hmmlearn GaussianHMM, 2 states, full covariance, 200 iterations, seed 20261127, fitted on x up to t−1 on an EXPANDING window, refitted
every 20 sessions, first fit after 500 observations. The state for trading day t = the FILTERED state of t−1 (forward pass over data to
t−1 only, never the smoothed / Viterbi path of the whole sample). After each fit the state with the larger variance is "STRESS", the
other "CALM". Nothing in the regime uses day t.

## Lists and reads
HOLD (hold_m1_1000), CASC (so_cascade__full), FLAGS (deployed arm F), WEAK (weak_day_long__full, result in ATR), GAPR (gap_or_retest__full).
R = (gross points − 0.25) / stop distance. Periods P1 → 2019-12-31, P2 2020-01-01 →, L2 2024-11-06 →.
- **H1 CALM** — kept = the trade's day is CALM, vs the rest (all five lists).
- **H2 WITH THE ARTICLE'S SIDE** — kept = long on a CALM day or short on a STRESS day, vs the rest (HOLD, CASC, FLAGS, GAPR; WEAK is long-only).
9 reads.

## Verdict per read — candidate needs all, else FAIL (the rules of 2026-11-26_cloud_plan_new_parts)
1. ≥ 30 kept and ≥ 30 rest trades in P1 and in P2.
2. kept − rest has the same sign in P1, P2 and L2.
3. P1 two-sided random-drop p (3,000 draws, seed 20261127) ≤ 0.05 after Holm over the list's reads.
4. P2 same test, p ≤ 0.10.
Forward only; no rule change from this run.

## Printed without a verdict
Share of days in STRESS by year; how often the state flips; NQ's own next-day return (prior close → close and 09:30 → 15:55, in ATR) by
state in P1 / P2 with t — the article's own claim on our market; the article's long/short rule on NQ daily closes at $5 a contract a flip.

Program research/programs/hmm_regime_filter.py → out/hmm_regime_filter.txt. One run (SMOKE=1: counts only). No rule changes after.

## Amendment 1 (2026-11-27, after the SMOKE counts, before any result)
The counts show the walk-forward model almost never calls STRESS before 2020: the "rest" side of H1 has 2 (HOLD), 20 (CASC), 27 (FLAGS),
6 (WEAK) and 14 (GAPR) trades in P1. H1 therefore cannot meet rule 1 (≥ 30 on both sides in P1) on any list and will be reported as FAIL
on counts. No replacement read is added: any substitute chosen now would be chosen knowing the split. H2 has ≥ 86 trades on every side
and is unaffected. Run note: the model fit is limited to one CPU thread (the counts check used many during the session).
