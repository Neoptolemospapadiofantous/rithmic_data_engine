# The flag plan — 2026-11-08 (supersedes the flag parts of plan_2026-11-05.md)

Every number here is a row of `research/README.md` dated 2026-11-08. NQ 1-minute bars 2010-07 → 2026-11-06, $5 a trade on 1 NQ.

## 1. What is traded

**Leg A — flags, arm F** (`config/lucid50flex_flags_wide_config.json`, dry unit `nq-executor-local@lucid50flex_flags_wide`)
- 1m chart only, flags registered 09:30-11:30 ET, only on the side of the morning gap (09:30 open vs prior RTH close).
- Wide shape: pole ≥ 3× the average bar, wick ≥ 30 % of its candle, pullback 5-70 % of the pole, no session-straightness filter.
- Entry = stop order 1 tick past the wick candle, valid 2 minutes; stop = 1 tick past the wick; target = 2.0 × the pole (1.25 until 2026-11-09, research/preregistered/2026-11-09_flag_quality_round2.md); flat 15:55.
  Nothing in between: no break-even, no trailing, no partial on one contract.
- ≤ 2 flags a day (a second flag after a stop-out or a win is fine; a third is not). Stand aside on mega-cap earnings and CPI mornings. (CPI wired into the dry arms 2026-11-09: config/skip_days/cpi.txt.)
- Expect: 224 flags a year on half the days, 16 % winners, median target 9 R, +0.28-0.30 R a flag in every period tested,
  1 NQ ≈ +$18.6k/yr (2020-26), worst drawdown $13.8k, losing runs of 30, ~35 % losing months.

**Leg B — ORB 15, gap side** (built 2026-11-09: range_break rb_touch/rb_stop_mid/rb_gap_first; dry unit `nq-executor-local@lucid50flex_orb15`, 1 MNQ)
- Range = 09:30-09:45. Stop order 1 tick past the range on the gap's side, first touch until 11:30, one a day.
- Stop at the range midpoint; hold to 15:55. Same skip days as the flags.
- Expect: +0.20 R (2010-19), +0.22 R (2020-26), 15 of 17 years positive, the flipped-direction control ≈ 0; 1 NQ ≈ +$18.5k/yr,
  drawdown $21.6k, stops 30-60 pts today. 2025-26 ≈ 0 — the weak spot. The 5-minute ORB (the old live one) loses in every version.

**One account rule — the first trade owns the day.** Whichever leg triggers first holds the account until it is closed; the other
waits. 1 NQ 2020-26: +$23k/yr (drawdown $18.2k). Both legs are the same gap-continuation bet (correlation 0.42): together they add
money, not smoothness.

**Reads (information, never filters)**: momentum since the open (≥ 0.26 ATR in the flag's direction = the strong third, ~3× the weak
third in both periods); after a strong first half hour the flags are the better ones. Shown live on /flags.

## 2. What is NOT done (tested, closed)
Closer targets, break-even, every trailing stop (a stop under the previous 1m candle makes +0.30 R into 0.00 R), > 2 flags a day,
flags against the gap, 2-5m charts added on one contract, winner-picking features / models / order flow / volume / volume profile /
sub-minute entries, tick-bar flags, Asia-London fades, overnight-range sizing (not robust), Asia/London hand-off reads, bond yields.

## 3. How to run it by hand (what /flags shows)
1. Before 09:30: gap side, earnings, CPI. No gap or a skip day → no trades.
2. 09:30-09:45: the ORB range forms; flags can already print — a flag that triggers first owns the day.
3. 09:45: if the account is free, place the ORB stop order (price, stop, size on the page); cancel it at 11:30 if untouched.
4. 09:30-11:30: every TAKE flag with the account free → stop order at the entry with stop and 1.25× target attached, within the
   "order until" time; ≤ 2 flags a day.
5. In a trade: do nothing until the stop or the target fills (15:55 flat).
6. Journal every trade on the page. Judge yourself on ≥ 30 trades, never on a week.

## 4. Automation (what is built, what is missing)
Built: the engine's wick_flag mode (arm F dry), market data from the collector, exchange brackets at exact prices, daily checks.
ORB-15 mode + dry arm built 2026-11-09 (engine replay parity: +0.19 R/trade vs research +0.20-0.22). Missing for real money: the "first trade owns the day" lock across the two instances (today each
instance has its own position state), the end-of-day drawdown guard, account wiring (Lucid/Tradeify login, `order_env_prefix`),
MNQZ6 → MNQH7 before 2026-12-10, and the bracket drill on the real account.

## 5. Decision points
- 40 forward flags on the dry arm F (≈ 2 months) and ≥ 30 journal trades: positive and close to the replay → go for an account
  sized for a $14k drawdown on 1 NQ (own capital or a large funded account), or MNQ at $130 risk on a prop evaluation.
- The ORB leg goes live only after its own dry record (it is weakest in the latest years).
- A third leg from another family (weak-day long or cascade, on MNQ) is the only way to cut losing months (35 % → ~21 %).
