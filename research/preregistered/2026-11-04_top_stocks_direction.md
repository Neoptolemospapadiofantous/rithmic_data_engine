# 2026-11-04 — Do the Nasdaq-100's biggest stocks tell where NQ is heading? (top-stock moves and earnings as filters)

Founder: "test as filters NQ earnings or NQ daily price change with the top 10 … to see where the market should be heading". Written
before the run. Read-only. Program `research/programs/top_stocks_direction.py`.

## Data
Daily OHLC from Nasdaq.com's public historical endpoint (downloaded 2026-11-02, scratchpad freedata/nasdaq): AAPL, AMZN, AVGO, GOOGL,
META, MSFT, NVDA, TSLA (the top 8 — COST and NFLX not downloaded) + QQQ, 2016-10-31 → 2026-10-30. NQ 1-min cache (ends 2026-03-05) →
overlap 2016-11 → 2026-03. Earnings reaction sessions = edge_lab events.csv `earn` (SEC 8-K 2.02, the first RTH session after the filing).
Equal weights (no point-in-time index weights). Every signal uses only data known before the trade: prior closes, and today's 09:30 opens
for trades entered after 09:30.

## Signals (fixed now)
- S1 BREADTH: of the 8, how many closed up on the prior day. Bull ≥ 6, bear ≤ 2, else neutral.
- S2 LEADERSHIP: prior-day equal-weight return of the 8 minus QQQ's. Bull > +0.3 %, bear < −0.3 %, else neutral.
- S3 OPENING BREADTH: of the 8, how many open above their prior close today (09:30). Bull ≥ 6, bear ≤ 2.
- S4 EARNINGS: on an earnings reaction session, the sign of the reporting stock's opening gap (vs prior close). events.csv does not
  name the stock, so the reporter = the one of the 8 with the largest absolute opening gap that morning (fixed before the run). Other
  days neutral.
- Comparison (what S1-S4 must beat): N1 NQ's own prior-day change (RTH close vs prior RTH close), N3 NQ's own opening gap.

## Reads
A. Direction alone: NQ 09:31 → 15:55 and 09:31 → 10:30 in the signal's direction, on its non-neutral days; net of 1.36 pts per round
   trip; mean pts, t, % up, random-direction control (400 draws, same days); periods 2016-19 / 2020-22 / 2023-26.
B. As a filter on the working legs (pair, cascade, weak-day long, gap retest 0.75 R; wf_trades with their `dir`): mean net pts per trade
   when the signal AGREES vs DISAGREES vs neutral, by period.

## Decision rule
A direction signal counts if net mean > 0 in all three periods, t ≥ 3 (8 signal × 2 horizons = 16 reads), beats random ≥ 97.5 %, AND
beats NQ's own matching signal (N1 for S1/S2, N3 for S3/S4) — otherwise it is NQ's own move restated. A filter counts if AGREE minus
DISAGREE ≥ 5 pts per trade on a leg in all three periods with ≥ 30 trades on each side; then it goes to the account simulator before any
build. Earnings were already tested on the cascade (2026-10-16_earnings_mornings.md: FAIL); S4 here is the direction of the reporting
stock's gap, which was not.

## Results
(appended after the run)
Run 2026-11-04 ~11:15 ET as written (out/top_stocks_direction.txt; 2016-11 → 2026-03, 2,310 NQ sessions; 200 earnings reaction mornings).

**A. Direction alone: 0 of 8 top-stock reads pass; none even positive in all three periods.** Best: S2 leadership → 10:30 +0.4 bps
(t +0.2, random 86 %). Following the top stocks to the close LOSES: S1 breadth −6.0 bps (t −2.1), S2 −6.4 (t −2.1); following the
reporting stock's gap on earnings mornings loses to 10:30 (−10.9 bps, t −2.3, 42 % wins). NQ's own prior-day change and gap behave the
same (N1 → 15:55 −6.5 bps, t −2.8): yesterday's direction, from NQ or its biggest stocks, slightly REVERSES the next day — too small to
trade after cost (fading N1 ≈ +3.7 bps net, t ≈ 1.6) and not a top-stock effect.

**B. As a filter on the legs: none passes** (AGREE − DISAGREE ≥ 5 pts in all three periods). Agree vs disagree flips sign between periods
in every leg × signal; often the trades AGAINST the stocks' direction did better (pair: disagree beats agree on S1 in all three periods
by 1.5-7 pts — not a usable filter either). Closest: cascade × S3 opening breadth +6.7 / +31.6 / −11.7. Earnings cells have 2-31 trades.

**Verdict: FAIL.** The biggest stocks' prior-day moves, opening breadth and earnings-day gaps do not tell where NQ is heading beyond
what NQ itself shows, and do not improve any working leg. No build. (8 of the top 10; equal weights; caveat recorded above.)
