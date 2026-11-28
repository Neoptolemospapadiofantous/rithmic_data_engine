# Dealer gamma as a regime on the four plan trades (pre-registered 2026-11-28, before any run)

Founder 2026-11-28: "test the dealer gamma" — after the question what besides volatility could serve as a ruler for the trades.

Known before the run (ledger 2026-11-11, NQ OPTIONS OPEN INTEREST, 0 of 5): on the same option data dealer gamma did not forecast the
day's volatility beyond HAR, first-hour follow-through or last-half-hour continuation, and walls did not hold. Never tested: gamma as a
kept-vs-rest read on today's trade lists. Expected from that record: FAIL.
Data limit, stated up front: the download holds the NQ.OPT parent only — from 2016 that is the QUARTERLY expiries; weekly and month-end
options (most of the near-dated gamma today) are not in it. This is a proxy for dealer gamma, not the full book.

## Data
`databento_20261110/opt_daily/<yyyymm>.csv.zst` (nq_options_extract.py: per session key K — records received before 09:00 ET of K — each
option's last open interest and settlement). Prices: edge_lab_filled/cache/NQ.csv. Trade lists, results unchanged, exactly as
2026-11-26_macro_regimes_revalidate: HOLD (10:00 momentum hold), CASC (so_cascade), FLAGS (deployed arm F), WEAK (weak-day long, in ATR).
R = (gross points − 0.25) / stop distance. Periods P1 2010-19, P2 2020-26, L2 2024-11-06 →.

## Measure, known at 09:00 ET of session D
Option set: rows with K = D, underlying = the calendar front quarterly future of D (nearest quarterly third Friday ≥ D), expiration after
09:30 of D, open interest > 0, settlement > 0. No limit on days to expiry (so the set exists every session). F = the prior session's
15:59 close. Implied volatility: Black-76, rate 0, T = (expiration − 09:00 of D) / 365 (min half a day), bisection in [1 %, 300 %];
settlement below intrinsic + 0.25 or no solution → the option is dropped. Gamma from the same model.
  NET = (Σ call gamma × OI − Σ put gamma × OI) / (Σ call gamma × OI + Σ put gamma × OI)   (dealers long calls, short puts; + = long gamma)
  SIZE = Σ gamma × OI × F² (calls + puts)
Fewer than 20 options in the set → unknown. A session with no K rows takes the last value at most 5 calendar days old.

## Regimes (kept = the regime is on, vs the rest of the list) — 3 × 4 lists = 12 reads
- G1 short gamma, relative: NET ≤ the 33rd percentile of NET over the prior 250 sessions (at least 120). Hypothesis: the trend trades
  (HOLD, CASC, FLAGS) earn MORE when kept; WEAK no direction stated.
- G2 gamma falling: NET of D < NET five sessions before.
- G3 small gamma: SIZE below its median over the prior 250 sessions (at least 120).

## Verdict per read — candidate needs all, else FAIL (the rules of 2026-11-26_macro_regimes_revalidate)
1. ≥ 30 kept and ≥ 30 rest trades in P1 and in P2.
2. kept − rest has the same sign in P1, P2 and L2.
3. P1 two-sided random-drop p (3,000 draws, seed 20261128) ≤ 0.05 after Holm over the list's 3 reads.
4. P2 same test, p ≤ 0.10.
Forward only; no rule change from this run.

## Printed without a verdict
Coverage per year (sessions with NET, median options in the set, median NET). G1 restricted to sessions whose set has ≥ 20 options
expiring within 35 days (the cleaner near-dated measure of 2026-11-11; about a third of sessions since 2017). NQ's own day by G1 / G3:
RTH range ÷ ATR and |09:30 → 15:55| ÷ ATR, P1 / P2.

Program research/programs/dealer_gamma_trades.py → out/dealer_gamma_trades.txt. One run (SMOKE=1: counts and coverage only).
