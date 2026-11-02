# 2026-11-02 — EURUSD and USDJPY: straight path through the US-data window (08:00 ET → T), the NQ path×direction mechanics
Written after ideas 1–6 were run (all failed) and BEFORE this one was run. Why: the NQ edge is "direction set early in the
dominant session, straight path selects the days". For the dollar pairs the dominant information burst is the 08:30 ET US data
window plus the NY/London overlap; the 08:00 ET start brackets it.
Rule: path eff = |close(T) − open(08:00)| / max(high − low 08:00…T, 1 pip) ≥ e → trade the side of close(T) − open(08:00) at T.
Time exit 14:00 ET.
Grid per pair: T ∈ {09:30, 10:00} × e ∈ {0.45, 0.60} × stop ∈ {0.25, 0.35} ATR × target ∈ {1R, 2R} = 16 × 2 pairs = **32 variants**.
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
EURUSD 572 trades, WR 39 %, −$4.4, PF 0.76, 1/12 years; USDJPY 370 trades, WR 42 %, −$4.1, PF 0.66, 1/7 years. **FAIL.**
