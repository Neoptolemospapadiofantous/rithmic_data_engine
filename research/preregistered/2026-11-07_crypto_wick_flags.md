# 2026-11-07 — Today's gap-side wick flags on BTC and ETH (written before the run)

Founder: "build and test all" — route C of the expansion map: more markets for a daily trade count. 2026-10-23_crypto_flags.md passed
BTC at maker cost on the OLDER flag rule; the current rule (wick flags, gap side, break entry, measured move) was never run on crypto.
Data: Postgres bars_1m BTCUSDT / ETHUSDT (Binance USDⓈ-M, 2020-01 → 2026-11), exported in the edge_lab cache format (ET wall clock).
The replay (wick_flag_replay.cpp, the strategy's own code) uses the 09:30-16:00 ET window of EVERY calendar day (crypto trades
weekends); "the gap" = the 09:30 price vs the prior day's 16:00 close — the overnight move. Config = arm D's with point value 1,
1 unit, the replay's daily loss limit disabled (it is in $ per NQ point and means nothing per coin). Read-only;
research/programs/crypto_wick_flags.py.
Cost per round trip (fraction of price): ZERO-FEE VENUE 0.02 % (Lighter-style zero fees + 1 bp slippage each side; +1 bp more on a
stop) and TAKER 0.12 % (Binance 0.05 % each side + 1 bp slippage each side; +1 bp on a stop). R = pts ÷ stop − cost ÷ stop.
PASS (zero-fee level): BTC R per trade > 0 in BOTH 2020-22 and 2023-26, pooled t ≥ 2.0, ETH > 0 in 2023-26 (second-market check), and
the gap side beats the other side (a both-sides run's against-gap trades) on BTC 2020-26. Reported: trades a day, weekdays vs weekends,
the taker level. A pass → a paper replay on the recorded zero-fee venue feeds before any live crypto code.

## Results
(appended after the run)
Run 2026-11-07 (research/programs/crypto_wick_flags.py → out/crypto_wick_flags.txt; replays out/crypto_wick_flags/{BTC,ETH}USDT_{gap,both}.csv).
**FAIL.** Zero-fee level, gap side, R per trade 2020-22 / 2023-26: BTC −0.11 / −0.26 (t −1.35 pooled, 0.27-0.35 a day); ETH +0.16 / +0.08
(t +0.96). At taker cost both lose heavily (BTC −1.9 R, ETH −0.5 R per trade): the flags' stops are tiny on crypto (median 0.14 % of
price on BTC, 0.21 % on ETH), so even 0.02 % of cost is 0.1-0.15 R. Weekends lose badly (BTC −1.38, ETH −0.68 R per trade).
Seen after the run, NOT tested: weekdays only at zero fee — BTC +0.11, ETH +0.32 R per trade. A weekday-only crypto test would be its own
registration (and the stop size makes it live or die on the real fill cost).
