# 2026-11-02 — EURUSD: London open (03:00 ET) range break
Why: London is the largest FX centre; its open brings the first real euro liquidity after a thin Asian session, and order flow
there sets European-hours direction.
Rule: range R = Asian (19:00 → 02:59 ET) or pre-London (02:00 → 02:59 ET). First completed 5-min bar 03:00 → 06:00 ET closing beyond
R → enter its side. Time exit 11:00 ET.
Grid: R ∈ {Asia, pre-London} × stop ∈ {0.20, 0.35} ATR × target ∈ {1R, 2R} = **8 variants**.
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


## Results 2026-11-02 (scratchpad oilfx/work/res_*.json; walk-forward 2011–24, cost included)
605 trades (44/yr), WR 33 %, −$8.5/trade, PF 0.64, 0/9 years. **FAIL.**
