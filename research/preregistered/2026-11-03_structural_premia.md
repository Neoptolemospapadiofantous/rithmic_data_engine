# 2026-11-03 — structural premia: equity drift (NQ) and the volatility risk premium — what would they pay on an own account?

Written BEFORE the run. Founder: "has to be another way" → "test all". Not patterns: premia paid for carrying risk. Both need an own
account (prop firms forbid overnight holds and options). Descriptive measurement, no fitting. Program `research/programs/structural_premia.py`.

## A. Equity drift on NQ (1m cache → RTH open/close, 2011-01 → 2026-10)
Long 1 NQ-equivalent, volatility-targeted to 15 %/yr (size = 0.15 / trailing-20-day realised vol, capped 2×), costs 1.36 pts per MNQ round
trip × 10 per NQ per rebalance, rebalanced daily at the close. Three holdings: FULL (close → close), OVERNIGHT only (16:00 close → next
09:30 open), INTRADAY only (09:30 → 16:00, the prop-legal part). Report CAGR on a notional account, Sharpe, max drawdown, worst year,
share of losing years, 2011-18 / 2019-24 / 2025-26.

## B. Volatility risk premium (VIX = 30-day implied vol of the S&P 500; realised = ES 1m cache close-to-close, next 21 sessions, annualised)
Per day: gap = VIX − realised(next 21). Report mean gap (vol points), share of days positive, the worst 21-day windows (crisis cost),
and the short-variance proxy (VIX² − RV²)/(2·VIX) in vol points with its worst periods. A proxy only — option prices are not owned, so this
says how big the premium is, not what a specific option strategy nets.

## Read
Descriptive: is there a premium after cost, how big, how deep its drawdowns — to decide whether the own-account route deserves a real test.

## Results (appended after the run)
Run 2026-11-03 ~11:00 ET as written. Output `research/programs/out/structural_premia.txt`.

**A. NQ drift (vol-targeted 15 %, after cost), 2011 → 2026-10:** FULL (close → close) CAGR 18.5 %, Sharpe 1.03, max DD 22.6 %, worst year
−19.1 % (2022), 2 losing years of 17. OVERNIGHT only: CAGR 12.1 %, Sharpe 1.02, max DD 17.7 %. INTRADAY only (the prop-legal part):
CAGR 5.2 %, Sharpe 0.44, max DD 25.9 %, 6 losing years, 2025-26 −4.1 %/yr. The premium is real and steady in this sample — and most of it
is earned OVERNIGHT, which prop accounts forbid. ⚠ Hindsight: 2010-26 was one of the strongest Nasdaq runs on record; the sample has no
2000-02 (−78 %) or 2008 (−50 %); a forward expectation should be well below 18 %.
**B. Volatility risk premium:** VIX exceeded the next 21 sessions' realised S&P vol by +3.3 vol points on average (median +4.3), on 83 % of
days, steady 2010-18 and 2019-24 (+3.5) but small in 2025-26 (+0.9). The short-variance proxy averages +1.35 vol pts with a crash tail:
worst windows all started 2020-02-14 … 21 (−250 to −300 pts) — one month erases years. Real premium, needs options and strict sizing.
Both are own-account income routes, not prop-account edges.
