# 2026-11-03 — the own-account drift route through 2000-02, 2008 and 2022 (Nasdaq-100 daily since 1986)

Written BEFORE the download. Founder: "more research". structural_premia.md found NQ drift vol-targeted 15 % → Sharpe ~1 on 2011-26,
a bull-market sample. This tests the same and simple crash protection on the full Nasdaq-100 history. Data: FRED series NASDAQ100
(daily close, public CSV) → data/regime/NASDAQ100_fred.csv; VIX history already owned. Program `research/programs/drift_long_history.py`.

## Strategies (daily close, decisions on today's close for tomorrow, no look-ahead; cost 0.02 % per unit of turnover + financing ignored —
futures carry is in the index-vs-futures basis, not modelled)
1 BUY & HOLD. 2 VOL-TARGET 15 % (size = 0.15 / trailing 20-day realised vol, cap 2×). 3 TREND: long only when the close > its 200-day
mean, else flat. 4 VOL-TARGET + TREND. 5 VOL-TARGET + VIX filter (flat when VIX ≥ 30; VIX from 1990).
## Report
CAGR, Sharpe, max drawdown, worst year, longest time under water, and each crash window (2000-03 → 2002-10, 2007-10 → 2009-03,
2020-02 → 2020-04, 2022) — for 1986-2026, 1986-2009 (the out-of-sample part relative to today's 2011-26 finding) and 2010-2026.
## Read (fixed now)
The own-account route deserves a real build only if some rule keeps Sharpe ≥ 0.6 AND max drawdown ≤ 35 % over 1986-2026, with
1986-2009 positive. Rules are textbook and fixed — no tuning.

## Results (appended after the run)
Run 2026-11-03 ~11:15 ET as written (out/drift_long_history.txt; FRED NASDAQ100 1986-01-02 → 2026-11-02, 10,290 closes).

**One rule passes the bar: VOL-TARGET 15 % + TREND (long only above the 200-day mean).** 1986-2026: CAGR 9.5 %, Sharpe 0.69, max drawdown
29.7 %, worst year −13.4 % (2008); crashes 2000-02 −21 % (index −82 %), 2008 −18 % (−53 %), 2020 −13 %, 2022 −11 % (−35 %). 1986-2009:
CAGR 7.3 %, Sharpe 0.58. Caveat: its longest time under water is 10 years (2000 → 2010).
| 1986-2026 | CAGR | Sharpe | max DD | 2000-02 | 2008 |
|---|---|---|---|---|---|
| buy & hold | 14.1 % | 0.63 | 82.9 % | −82 % | −53 % |
| vol-target 15 % | 13.1 % | 0.82 | 45.3 % (fails the DD bar) | −45 % | −31 % |
| trend 200d | 11.1 % | 0.67 | 60.9 % | −50 % | −24 % |
| **vol-target + trend** | **9.5 %** | **0.69** | **29.7 %** | **−21 %** | **−18 %** |
| vol-target + VIX < 30 | 10.4 % | 0.69 | 54.7 % | −50 % | −22 % |
The 2011-26 finding (CAGR 18.5 %, Sharpe ~1) shrinks to Sharpe 0.6-0.8 over 40 years. Price index (no dividends) ≈ futures + cash interest
− dividends; costs 0.02 % of turnover; fixed textbook rules, no tuning. An own-account core: ~7-10 %/yr, ~30 % worst drawdown, long
flat stretches possible.
