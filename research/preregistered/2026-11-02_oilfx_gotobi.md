# 2026-11-02 — USDJPY: Tokyo 09:55 JST fix on gotobi days
Why: Japanese importers settle dollar payments on "gotobi" days (5th/10th/15th/20th/25th/30th; weekend → previous Friday; Feb
month-end for 30th) and buy dollars into the 09:55 JST Tokyo fix → USDJPY bid into the fix, released after.
Japanese holidays are NOT removed (no calendar) — noted.
Rule (pre): long USDJPY from fix−H to fix (09:55 JST = 19:55 or 20:55 ET). (post): short USDJPY from fix+5 for H minutes.
Grid: mode ∈ {pre, post} × H ∈ {60, 120} × stop ∈ {0.15, 0.30} ATR (no target, time exit) = **8 variants**. The other-day control is
exactly the non-gotobi days.
## Common method (all 2026-11-02_oilfx_* files; written BEFORE any data was looked at)
Data: HistData.com free 1-minute BID bars 2010-01 → 2026-10 (wtiusd, eurusd, usdjpy), file clock assumed New York local with DST
(2026-10-31 finding) — CALIBRATED FIRST: WTI must spike at 10:30 ET on Wednesdays (EIA) and EURUSD at 08:30 ET on NFP Fridays in
both winter and summer; if not, nothing below is run until the clock is fixed. Trading day = 17:00 ET → 17:00 ET; ATR = mean of the
14 prior trading-day high−low (days with < 50 % of minutes skipped). One trade per day per variant, entry at the next minute open after
the signal, stop before target inside a minute, flat by 16:45 ET at the latest (each idea sets an earlier time exit).
Contracts / cost per round trip per micro: WTI → MCL $100/pt, 2 ticks ($2.00) + $1.50 = $3.50; EURUSD → M6E 12,500 €, 2 ticks $2.50
+ $1.50 = $4.00; USDJPY → MJY (1.25 M ¥ — corrected 2026-11-02 AFTER a first run at 12.5 M (that is 6J; first-run JPY numbers void, scaled $ 10× too big vs the fixed cost); rule and grid unchanged; price = 1/USDJPY, long USDJPY = short MJY) 2 ticks $2.50 + $1.50 = $4.00.
Walk-forward 2011-01 → 2024-12: each month trades the variant with the best net $ over the prior 12 months (stand aside if ≤ 0).
Controls on the walk-forward trades: (a) random direction, 1,000 seeds — real net must beat ≥ 95 %; (b) other-day random timing —
each trade moved to a random OTHER trading day of the same month at the same clock entry/exit and direction, 200 seeds — real net
must beat ≥ 95 %. (No same-day 09:45–14:00 twins: known look-ahead.)
PASS = walk-forward net > 0, WR ≥ 55 % or PF ≥ 1.4, ≥ 20 trades/yr, positive in ≥ 70 % of years (2011–24), both controls clean,
and the holdout 2025-01 → 2026-10 (walk-forward continued, looked at ONCE) net > 0 with ≥ 30 trades. Reported: net $/trade/micro,
net per 1R, years positive, worst year, daily P&L correlation with the NQ 10:00 path×direction pair trades.


## Results 2026-11-02 (scratchpad oilfx/work/res_*.json; walk-forward 2011–24, cost included) (MJY 1.25 M ¥)
349 trades, WR 45 %, $0.00/trade, PF 1.00, 3/7 years; every variant negative full-sample (best pre_H120 ≈ +$2.7 gross vs $4 cost). The gotobi bid is real gross (random-direction 100 %, other-day 97 %) but smaller than the cost of a micro. **FAIL.**
