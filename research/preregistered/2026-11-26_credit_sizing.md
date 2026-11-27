# Size by credit stress (pre-registered 2026-11-26, before any run)

Founder: "test the sizing" — after the 3D page's observations: the setups earn more after credit spreads widened, flags do worst
in calm, easing conditions. Not a filter (every trade is still taken): bigger after stress, smaller in calm.

Known before the run: credit widening passed as a take-only read on the NQ cascade (Holm 0.03) and missed on ES (p 0.051); on
flags it held in 2010-19 only as a kept-vs-rest read; the calm cell (S2) was found by looking at the same NQ trades, so NQ cannot
confirm it. Earlier sizing tests in the ledger (volatility sizing, eval / funded sizing, score sizing) all failed.

## Rules (fixed)
Credit = Moody's Baa − 10-year spread (FRED BAA10Y), change over 5 sessions, last observation dated at least 2 calendar days
before the trade. Real yield = DFII10 change over 20 sessions, same lag.
- S1 CREDIT SIZE: 1.5 units after the spread widened (> 0), 0.5 after it tightened (< 0), 1 when unchanged or unknown.
  On FLAGS, CASCADE, WEAK-DAY LONG.
- S2 CALM HALF: 0.5 units when the spread tightened AND the real yield fell, else 1. On FLAGS.

## Data
NQ lists (results unchanged): out/flags_abkcfg_trades_filled.csv, so_cascade__full.wf_trades.csv, weak_day_long__full.wf_trades.csv.
ES twins for confirmation: out/flags_abkcfg_trades_ES.csv, es_cascade__full.wf_trades.csv, es_weak_day__full.wf_trades.csv.
R = (points − cost) / stop distance, cost NQ 0.25 / ES 0.10; weak-day long in ATR (no stop). P1 2010-19, P2 2020-26, L2 2024-11-06 →.

## Measure — at EQUAL average size
gain = size-weighted mean result − plain mean result (so the sized book carries the same average exposure as the flat one).
Drawdown = worst peak-to-trough of the cumulative result with sizes divided by their mean, trade order by date.

## Verdict per rule × list — PASS needs all, else FAIL
1. gain > 0 in P1 and in P2, and ≥ 0 in L2 (NQ).
2. NQ 2010-26: one-sided p ≤ 0.05 after Holm over the 4 rule × list cells; p = share of 5,000 shuffles of the sizes across the
   list's trades with a gain ≥ the real one (seed 20261126).
3. Drawdown at equal average size no more than 10 % deeper than flat in P1 and in P2 (NQ).
4. ES twin: gain > 0 in P1 and P2, and one-sided shuffle p ≤ 0.10 on ES 2010-26.
A PASS is a sizing candidate for the dry books (forward only), not a live change.

## Printed without a verdict
The 10:00 hold under S1; share of trades at each size; gain per year (count of years better); total result flat vs sized.

Program research/programs/credit_sizing.py → out/credit_sizing.txt. One run. No rule changes after.
