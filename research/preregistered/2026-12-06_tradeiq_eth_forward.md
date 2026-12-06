# TradeIQ trend rule on ETH, 15-minute chart — forward record, pre-registered 2026-12-06

Founder 2026-12-06: "test 1,3,4,8" (item 8). The rule failed 0 of 12 in 2026-12-06_tradeiq_three_tools.md; ETHUSDT 15m was the
nearest miss (1,091 trades 2020-01 → 2026-12, +0.281 R, t 2.59, 6 of 7 years, above the random-entry twin). It was the best of 12
cells, so the backtest cannot be trusted alone. This is a forward record: no orders, no paper-fleet change, read-only.

Rule, frozen (the code of research/programs/tradeiq_three_tools.py, unchanged): 15-minute ETHUSDT candles from Postgres bars_1m;
gate EMA 13 > / < EMA 34 and the previous UTC day's close above / below its daily EMA 50; entry = ATR 10 × 3 trailing-line flip
with volume ≥ 1.2 × the 20-candle mean, filled at the next open; stop 2 × ATR 14 (1 R); exit when the line flips back; one position
at a time; cost 10 bps a round trip. The walk always starts at 2025-06-01 so the open-position state is the same on every run.

Recorded: trades with a signal candle at or after 2026-12-07 00:00 UTC → data/tradeiq_forward/{trades.csv,report.md}
(research/programs/tradeiq_eth_forward.py, user timer `tradeiq-eth-forward.timer`, daily).

Judged ONCE, when 100 forward trades are closed (about 8 months at the backtest's rate): PASS only if mean net R > 0 with t ≥ 2 AND
the mean is above the 95th percentile of 500 same-size random-entry draws over the same period (gate and line already agreeing,
same stop and exit). Before that the report says RUNNING and nothing is concluded. A pass makes it a candidate for a crypto paper
variant, nothing more.
