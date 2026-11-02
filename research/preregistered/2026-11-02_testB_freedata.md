# 2026-11-02 — Test B: free-data proxies for mega-cap lead, economic surprise, internals / gamma

Written BEFORE any run below (data downloaded, nothing computed yet). Founder: "test all" on ideas that need data we
do not own; paid data (Databento stock bars / imbalances) waits on the API key, so this tests what FREE public data allows,
as honest proxies. Downloads: session scratchpad `freedata/<source>/` with `SOURCE.txt` (URL + date). Analysis code lives in
the scratchpad (no Python in the repo). Nothing is tuned after the run; a fail is a fail.

## Data (free, no login)
- **Mega-caps**: Nasdaq.com public historical endpoint, daily OHLC split-adjusted, NVDA AAPL MSFT AMZN META GOOGL AVGO TSLA
  + QQQ, **2016-10-31 → 2026-10-30 only** (the endpoint serves 10 years). Stooq now sits behind a JavaScript proof-of-work
  check (not bypassed). So every mega-cap test runs 2016-11 → 2024-12 (in-sample) + 2025-01 → 2026-10 (holdout).
- **Earnings**: `data/edge_lab/cache/events.csv` (SEC 8-K item 2.02 reaction sessions, NVDA AAPL MSFT AMZN GOOGL META AVGO —
  TSLA not in it) and, as a second definition that includes TSLA, "a mega-cap gapped ≥ 5 % at its open" (own gap days).
- **Economic releases**: Philadelphia Fed Real-Time Data Set (free): `employmvmd.xlsx` (payrolls, every monthly vintage) and
  `pcpimvmd.xlsx` (headline CPI, every vintage). Release days from `data/edge_lab/cache/releases.csv`. **No free consensus
  history was found** (FRED/ALFRED vintages refuse scripted download; consensus is a paid product), so surprise is a PROXY:
  - NFP: first-release monthly change minus the mean of the previous 3 monthly changes as published in the previous vintage.
  - CPI: first-release month-on-month % minus the mean of the previous 3 m/m % in the previous vintage.
  - z = proxy ÷ the std of the previous 24 proxies (only past values); "big" = |z| ≥ 1.
- **Gamma / internals**: SqueezeMetrics `DIX.csv` (free, 2011-05 → 2026-10: SPX close, DIX, GEX — S&P 500 options, not
  Nasdaq). No free NYSE $TICK / $ADD history and no free 0DTE dealer-gamma history were found (checked CBOE: only index
  daily prices / put-call archives). GEX qualifies (≥ 5 years) and is tested; feature = the PRIOR day's GEX percentile in its
  own past 252 days.

## Strictness
Prior-day stock / GEX features use the close before today's open. Release surprises (08:30) are used only for outcomes
measured from 09:30. NQ prices = `data/edge_lab/cache/NQ.csv` 1m (ET wall clock stored as UTC). Intraday NQ legs only
(09:30 open → 10:00, 09:30 → 15:59 close, range) so contract rolls never enter; gaps use QQQ (prior close → open).

## P — prediction tests (each vs 2,000 shuffles of the feature across days; pass = permutation p < 0.05 in-sample AND same
sign in the holdout)
1. `rs` = EW basket return − QQQ return (prior session) vs today's QQQ gap, NQ 09:30→10:00, NQ 09:30→15:59 (Spearman) → 3
2. `br` = how many of 8 closed up (prior session) vs the same three outcomes → 3
3. Earnings (events.csv) reaction sessions: does NQ's 09:30→15:59 continue the QQQ gap sign? continuation rate vs the
   shuffle control = random non-earnings days drawn from the same |gap| quintiles → 1; same for own-gap ≥ 5 % days → 1
4. NFP proxy z vs NQ 09:30→10:00 and 09:30→15:59 (signed Spearman) and |z| vs |NQ 09:30→10:00| (magnitude) → 3
5. CPI proxy z: same three → 3
6. GEX percentile (prior day) vs NQ RTH range ÷ ATR14 and vs |09:30→15:59| ÷ ATR → 2
P total: 16.

## F — trade filters on existing trade lists (fixed rules; 12 variants)
Trade lists: funded gap retest `gor075_s35.wf_trades.csv` (walk-forward, 2014+) and the plan's eval book `e2e_eval.csv`
(path_dir / opening_drive / hold, 2020+). Each trade's R = net ÷ stop (as in those files; gap retest net = today-cost net).
- F1 gap retest, keep only when sign(rs) = trade direction; F2 the plan book, same → 2
- F3 gap retest, skip a long when br ≤ 2 and a short when br ≥ 6; F4 plan book, same → 2
- F5 gap retest only on earnings reaction days (events.csv); F6 plan book, same; F7/F8 the complements (skip those days) → 4
- F9 gap retest skip big-surprise (|z| ≥ 1, NFP or CPI) days; F10 plan book, same → 2
- F11 gap retest only when prior GEX percentile ≤ 33 (low gamma → wider ranges); F12 plan book, same → 2
Judged (adapted readiness v2, since these are filters on existing walk-forward trades, not new edge_lab ideas): kept trades
in-sample have expectancy higher than all trades, beat 2,000 random same-size subsets at p < 0.05 (R3-style control),
positive in 2016-20 and 2021-24 where the list covers them (R4), still positive at 2× cost (R5: +1 extra cost per trade,
0.91+0.45+k·ATR as today), and the holdout 2025-01 → 2026-10 kept trades net > 0 with t ≥ −1 (R8). R9 (t ≥ 3 on the
difference) reported. Fewer than 30 kept trades = inconclusive.

## 25K account test
passers.py machinery, baseline eval De {'path_dir':4,'opening_drive':4,'hold':4} → funded gap retest {'g':2}
(1.6 mo median, 83 % ≤ 3 mo, $2,655/yr). Each filter that passes is applied to its list(s) and re-run; for transparency the
two filters with the best in-sample difference are also run even if they fail (flagged as such). ADD only if median first
payout and ≤ 3 mo share beat the baseline without cutting net/yr.

**Total variants: 16 + 12 = 28** (≤ 30).

## Results (run 2026-11-02, after everything above) — nothing adopted
Scratchpad `testB/` (feat.py, pred.py → pred_out.txt, filt.py → filt_out.txt, acct.py → acct_out.txt). In-sample 2016-11 →
2024-12 for mega-cap tests, 2010 → 2024 for releases, 2012-05 → 2024 for GEX; holdout 2025-01 → 2026-10-16 (cache end).

**P — prediction (Spearman, p from 2,000 feature shuffles)**
| test | n | rho | p | holdout rho | verdict |
|---|---|---|---|---|---|
| rs → QQQ gap / 10:00 / close | 2,020 | −0.009 / +0.005 / −0.013 | 0.69 / 0.83 / 0.57 | −0.05 / −0.02 / −0.06 | FAIL ×3 (sign hit 50-52 %) |
| breadth → gap / 10:00 / close | 2,020 | −0.031 / −0.013 / −0.018 | 0.17 / 0.56 / 0.42 | −0.02 / −0.07 / −0.11 | FAIL ×3 |
| earnings (8-K) gap continues to close | 174 | 52.3 % vs 51.0 % matched | 0.77 | 42 % vs 43 % | FAIL |
| own gap ≥ 5 % days, same | 189 | 55.0 % vs 51.7 % | 0.39 | 51 % vs 42 % | FAIL |
| NFP proxy z → 10:00 / close / abs | 169 | +0.02 / +0.10 / −0.01 | 0.81 / 0.21 / 0.88 | 13 releases | FAIL ×3 |
| CPI proxy z → 10:00 / close / abs | 166 | +0.11 / **+0.18** / +0.04 | 0.16 / **0.020** / 0.59 | +0.44 / +0.24 / +0.09 (10 releases) | close: PASS by the letter, but 1 of 16 at p 0.02 is what chance gives (Bonferroni 0.003); and the proxy is NOT a surprise — Oct-2022 CPI (huge downside miss, NQ +7 %) reads z +0.74, Sep-2022 (hot) −0.23. Not usable. |
| GEX pct (prior day) → range/ATR, abs(o→c)/ATR | 3,179 | **−0.196 / −0.143** | < 0.001 | −0.12 / −0.08 | PASS — low gamma = wider days; partial rho after prior VIX −0.17 (holdout −0.07): mostly beyond VIX. Describes size, not direction. |

**F — filters (R per trade, today's cost)** — all 12 FAIL. Best in-sample: plan book breadth veto +0.242 R vs +0.165 (p 0.026)
and rs-agree +0.248 (p 0.042), but both negative in 2020 and WORSE than unfiltered in the holdout (+0.095 / +0.151 vs +0.171).
Gap retest: rs-agree +0.107 vs +0.066 (p 0.10, holdout −0.016); GEX ≤ 33 +0.138 vs +0.079 (p 0.057, holdout +0.227 on 48);
earnings-only / skip-earnings / skip-big-surprise no difference (skipping surprise days drops 22 trades at +0.54 R).

**25K** (passers.py; baseline reproduced 1.6 mo / 83 % / $2,655): breadth veto on the eval book 2.0 mo / 69 % / $2,251;
rs-agree 2.5 mo / 60 % / $1,772. Both worse — not adopted.
