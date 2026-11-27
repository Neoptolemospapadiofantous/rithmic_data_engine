# Trade every day, $100-500 a day, high winning-day rate — one account, all research-ready setups (pre-registered 2026-11-11)

Founder: "how about we find a way to trade every day up to 100-500 a day. we need high win days".

## Known before (do not re-litigate)
Setups correlate +0.6-0.7 by day (2026-10-18); every-day book of confirmed setups +10.6 pts/session 2019-26, 2010-18 ≈ 0-2 (10-18);
profit locks on loose streams lowered net (10-19). New here: the daily STOP-AT-+$X / STOP-AT-−$Y rule across the whole book, measured
on WINNING DAYS, at $5 a contract.

## Legs (walk-forward trades, entry/exit times; data/readiness/reports/<id>__full.wf_trades.csv, 2011 → 2026-11)
so_cascade, gap_or_retest, strong_open, gap_breakout, bdh_opt, flag5_trend (the RESEARCH-READY NQ setups), weak_day_long, and the
validated 10:00 momentum $300 / 30 pt plan (research/programs/m10_validate.py, rebuilt with times). P&L per 1 NQ = (gross pts − 0.25) × $20.

## Day rule
All legs' trades in entry-time order; ONE position at a time (a trade entering before the open one exits is skipped). Stop taking new
trades once the day's realised P&L ≥ +$T (T = 100, 200, 300, 500, none) or ≤ −$L (L = 300, 600, 1000, none). 20 cells.
Program research/programs/daily_book_win_days.py → out/daily_book_win_days.txt.

## Read-outs per cell and period (2011-19, 2020-26, 2025-26)
% of sessions traded, winning days % (of traded days), $/traded day, $/yr, t (daily), worst day, max drawdown, longest losing run.

## Verdict (fixed now)
A cell gives the founder's "every day, high win days" if: traded ≥ 70 % of sessions, winning days ≥ 60 % of traded days, $/day > 0 with
t ≥ 2 in 2020-26, 2011-19 $/day > 0, 2025-26 > 0. 20 cells → a lone pass with t < 2.9 is a candidate only. Compared with the
no-cap book (T = L = none).

## Result 2026-11-11 (after the run; rules unchanged) — 0 of 20 cells pass (out/daily_book_win_days.txt)
All 8 legs, 1 NQ, $5, one position at a time: traded 79 % (2011-19) / 82 % (2020-26) / 63 % (2025-26) of sessions, but WINNING DAYS
only 44.6-45.7 % / 47.7-51.6 % / 47.6-52.0 % in every cell (need 60 %). $/day +39-44 / +270-302 / +449-511, t 2.5-2.9 / 3.6-3.9 / 1.9-2.2;
worst day −$4,835 / −$21,450; max drawdown $12k / $43-47k. The daily stops barely change anything: weak_day_long (no stop, 09:30 →
15:55) enters first and holds the account on its days, and most other days carry ONE trade. Its −1,072-pt day (2025-11-20) and
+2,119-pt day (2025-04-09) are real moves, not a data error. Not pre-registered, shown for the reason above: without weak_day_long the
book trades 77-79 % of sessions, winning days 42-48 %, worst day −$5.5k to −$9.2k, max DD $21-30k (2020-26), 2025-26 t 0.7-1.2.
Why: these setups are 1:2-style trades (wins ~35-45 % of trades) — a daily profit cap cannot lift the share of green days when a day is
one trade. High winning-day rates come only from small-target / wide-stop geometry, which weakened every setup except the 10:00 plan
(2026-11-11_high_winrate.md Part B). Dollar sizes in 2020-26 come from ATR-scaled stops (100-280 pts at today's volatility).
