# TradeIQ "3 tools" trend system (Instagram post DgeuGjix1ad, 2026-12-03) — pre-registered 2026-12-06, before any run

Founder 2026-12-06: "test this" + the post link. Transcript and caption read from the post itself (kept out of the repo; the rule
below is everything the video states).

## The rule as the video states it
1. Trend gate: longs only when EMA 13 > EMA 34 on the chart AND the last completed daily candle closed above its daily EMA 50.
   Shorts only when both point down. Otherwise stay out. Claim: "stay out about a third of the time" on BTC / ETH / SOL.
2. Entry: a trailing line follows price; a candle CLOSING through it is a signal. Only "Strong" signals are taken: volume at
   least 1.2 × its average, the ribbon agrees, the daily trend agrees ("the exact same two checks as the gate").
3. Exit: stop 2 × ATR from the entry (= 1 R); the trade stays open until a candle closes back through the trailing line.
Claim: "+18 R" on one Ethereum trade this year; "most trades are small losses".

## What the video does not state, fixed here before the run
- Chart timeframe: not stated → 15 minutes, 1 hour, 4 hours, each judged.
- Trailing line: ATR trailing line of the Supertrend kind, ATR 10 (Wilder) × 3 (the TradingView default). Reported beside it, NOT
  judged: ATR 10 × 2.
- Ribbon = EMA 13 vs EMA 34 (the video says Strong uses the gate's own two checks).
- Volume average = mean of the previous 20 bars (signal bar excluded). Stop ATR = ATR 14 (Wilder) at the signal bar.
- Fill: next bar's open after the signal bar. Stop checked on each bar's low / high, filled at the stop or at the open when the
  bar opens beyond it. Trail exit: the bar closes with the trailing line flipped against the trade → next bar's open. One position
  at a time. Daily gate reads the PREVIOUS completed day (futures day 18:00 → 17:00 ET, crypto UTC day).
- Markets: NQ and ES (Postgres bars_1m, 2010-07 → 2026-12, all hours), BTCUSDT and ETHUSDT (bars_1m, 2020-01 → 2026-12).
- Cost per round trip: NQ 0.25 pt, ES 0.10 pt, crypto 10 bps of the entry price. Result in R (net points / (2 × ATR 14)).
- Breaks: a data gap over 4 days, and for NQ / ES each quarterly roll (third Friday of Mar / Jun / Sep / Dec, 09:30 ET; the
  history is the unadjusted front contract). No entry in the 60 bars after a break; a trade open across a break is dropped.

## Judged: 12 cells (4 markets × 3 timeframes), one rule
A cell PASSES only if ALL hold:
- at least 100 trades;
- mean net R > 0 with t ≥ 3;
- positive mean R in at least 70 % of the calendar years that have 5 or more trades;
- mean net R > 0 over 2025-01 → 2026-12;
- beats the twin: mean R above the 95th percentile of 500 same-size draws (matched per year and side) from entries taken at random
  bars where the gate AND the trailing line already point the same way (same stop, same exit). This asks whether the signal adds
  anything over simply being in the trend.

Printed, not judged: the same signals without the gate and volume checks (every trailing-line flip); share of bars the gate says
stay out; win rate; best trade in R; longest losing streak; R per year; the ATR 10 × 2 line.

VERDICT: PASS n of 12 / FAIL. A pass is a candidate for a paper variant, nothing more. Program
research/programs/tradeiq_three_tools.py → out/tradeiq_three_tools.txt. Read-only.
