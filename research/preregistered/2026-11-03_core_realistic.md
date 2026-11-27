# 2026-11-03 — making the own-account core realistic: MNQ contract granularity vs QQQ, idle-cash interest

Written BEFORE the run. Founder: "more research" (plan step 6.4). The core (Nasdaq-100 vol-target 15 % + 200-day trend) was simulated with
fractional sizing. In reality 1 MNQ ≈ $2 × the index (≈ $50k notional today), so a small account may hold 0 contracts. Program
`research/programs/core_realistic.py`. Data: FRED NASDAQ100 (owned), FRED DTB3 3-month T-bill (public, downloaded to data/regime/).

## Versions (daily, decision on the close, no look-ahead)
1 FRACTIONAL (as before) + T-bill interest on the uninvested part (1 − w when w < 1, and the full balance when flat).
2 MNQ INTEGER: contracts = floor(balance × w ÷ (2 × index)); interest on the whole cash balance (futures need only margin);
  1.36 pts per MNQ round trip on every contract change; roll cost 0.5 pt per contract per quarter.
3 QQQ FRACTIONAL: index return − 0.20 %/yr expense ratio on the invested part, $0 commission, 0.01 % spread per turnover;
  T-bill on the uninvested part; dividends ignored (conservative).
Starting balances $5k, $25k, $50k, $100k; periods 2011-2026 and 1986-2026 (1986 T-bill data starts 1954; for MNQ-integer the 1986-2009
index is scaled as if MNQ existed). Report CAGR, Sharpe, max DD, and for MNQ the share of days the core wanted exposure but held 0 contracts.

## Read
Which instrument to use for the own-account core at each balance size; whether the T-bill interest changes the picture.

## Results (appended after the run)
Run 2026-11-03 ~12:00 ET as written (out/core_realistic.txt) + a today-sizing check added after.

**With T-bill interest on idle cash the core is better than first measured:** 1986-2026 CAGR 10.8 %, Sharpe 0.78, max DD 21.9 % (was
9.5 % / 0.69 / 29.7 % without interest — the flat periods after 2000 and 2008 earn T-bills). 2011-2026 CAGR 13.1 %, Sharpe 0.87.
**QQQ (fractional shares) reproduces it** at every balance: 13.0 % / 0.86 / 21.4 % (2011-26), 10.8 % / 0.77 / 21.8 % (1986-2026).
**MNQ futures do NOT work for a small account TODAY:** the back-test from 2011 looks fine at $25k only because the index was ~2,300 then.
Today (index 27,990): 1 MNQ = $55,980 of exposure; at the current target weight 0.68 the account needs ≈ **$82,500 to hold even one MNQ**,
and ≈ $250k before contract rounding is within ~1/3. From $5k in 2011 the MNQ version held 0 contracts on 81 % of the days it wanted
exposure (CAGR 3.2 %).
**Use QQQ (or another Nasdaq-100 ETF with fractional shares) for the own-account core until the balance is ≥ ~$250k**; futures after.
Expense ratio 0.20 %/yr and dividends (~0.6 %, ignored here) roughly offset.
