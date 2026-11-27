# The hand plan on a prop account — 2026-11-19

Two trades taken by hand from the dashboard page `/flags`, on one account now and on weekly prop evaluations later.
Nothing here places an order: the page shows what to do, the founder places the orders, and the page tracks the account.
Research rows: `research/README.md` (2026-11-19 block). Page code is in the `bot` repo and is uncommitted, like this document.

## 1. The two trades

| | 1-minute flag on the gap side | 10:00 momentum |
|---|---|---|
| When | 09:30–11:30 ET, at most 2 a day, one at a time | one decision at 10:00:00 |
| Side | the morning gap (09:30 open vs the prior close) | the direction of the last 45 minutes |
| Checks | no mega-cap earnings / CPI morning; pole ≥ 3 × a normal bar; pullback 5–70 %; wick ≥ 30 % of its candle, closing in the trade-side half | straightness ≥ 0.30; price on that side of the 09:30 VWAP and of the open; not in a flag trade |
| Entry | stop order 1 tick past the wick candle | at the market in the first minute; late only at 10:03 after a wick off EMA 9 / 20 (a lead) |
| Stop | 1 tick past the wick | 1 R = 0.15 × the mean day range of the last 14 sessions |
| Exit | target 2 × the pole, flat 15:55 | part off at +1 R, the rest with its stop at the entry, flat 15:54 |
| Size | micros for the account's dollar risk per flag, from the flag's own stop | micros nearest the account's dollar risk for the day's stop (≥ 2; an odd count takes the larger part off) |

Rule sources: flags = `config/abk_flags_config.json` (arm F); 10:00 = `ui/routers/wickflags.py` `_m10_day` (checked against
`research/programs/hand_round2.py` on shared days: 0.49 / 0.50 / 4.94 R).

## 2. What to expect (history, ideal fills, real dollars, $2.32 a micro)

- Own account at $130 a flag / $600 on the 10:00 trade: about +$19.5k a year 2020–26 (+$15.9k in 2025–26), deepest drawdown $6.4k.
- 29 % of trading days are green; the longest red run was 17 days. Flags win 14 % of the time; the 10:00 trade is green on about 66 % of its ~38 days a year.
- Last six months (2026-05-19 → 11-18): +$15.3k, low point −$5.2k at the end of July, five days made more than the whole total.
- Tested today and NOT adopted: looser triggers, pullback entries, stops at EMA / VWAP levels, volume filters, calendar skips on the 10:00 trade, trails on either trade, "wick off the EMA and band" as a grade.
- Leads for sizing by hand only: flags on Fridays, flags when VIX closed above 3-month VIX, smaller on quiet days, caution in expiry week.

- On months the flag rule had never seen (2026-03-20 → 09-18, filled in after the rule was chosen): +0.23 R a flag on 109 flags — positive,
  not significant, about half the long-run rate. The 10:00 trade on 2025–26 with those months included: +0.27 R (82 days). Plan on the lower figures.
- Short sessions: the 10:00 trade is never taken on a holiday or an early close (untested there; the page stands it aside). Flags were
  tested on short sessions; the page warns with the closing time. Next: 2026-11-26 (Thanksgiving) and 11-27.

## 3. The account on the page

`/flags` → **The account** panel (API `GET/POST /api/flags/account`; rules in `data/flags_forward/account.json`, every saved version in
`account_log.jsonl`; trades in `data/flags_forward/journal.jsonl` under the account's name).

- Default rules = Lucid Pro 50K evaluation: start $50,000, target +$3,000, max loss $2,000 trailing the end-of-day balance, locking at
  $50,100 once the balance has been above $52,100, daily loss limit $1,200, $130 a flag, $600 on the 10:00 trade, 2 flags a day,
  2026-11-20 → 2026-11-30. **Set them to the real account in the panel's settings before the first trade** (presets: Lucid Pro 50K
  evaluation / funded, Lucid Pro 25K evaluation; every field can be edited).
- State, computed from the logged trades: balance, max-loss level, room, today's P&L against the daily limit, distance to the target,
  days left, and the dollar risk the next flag and the 10:00 trade may carry (cut to the room / the day's limit minus open risk).
- Status: CLEAR TO TRADE · REDUCED SIZE · STOP FOR TODAY · ACCOUNT BREACHED · TARGET REACHED. On the last three both pads turn red.
- The broker is the truth: "broker balance now" in the settings re-bases the page's number.

## 4. The mechanism, every day

1. Account panel: clear, reduced or stop, and the dollars each trade may risk.
2. Regime block: how big the day is likely to be (never the side).
3. The two pads: act only on green GO.
4. Place the order with the pad's side, size, stop and target.
5. Press "log the flag" / "log the 10:00 trade" (pre-filled from the pad); correct the fill and the size.
6. Close the trade in the panel when it is out ("stopped", "out at entry", or the exit price). The 10:00 trade is two rows: the part
   that comes off at +1 R and the runner.
7. End of day: compare with the broker and re-base if needed.

Blowing the current account is acceptable (founder, 2026-11-19). Do not size down or skip signals to protect it.

## 5. The prop plan after this account (Lucid Pro 50K)

Rules read on support.lucidtrading.com on 2026-11-19: evaluation +$3,000, $2,000 end-of-day trailing max loss (locks at $50,100 after
$52,100), one-day pass allowed, no time limit, no activation fee, 40 micros; the cheaper version has a $1,200 daily loss limit. Funded:
payout when the balance is ≥ $52,600 with ≥ $500 of profit and the best day ≤ 40 % of the cycle's profit; $2,000 first, $2,500 later,
90 % to the trader, any day. Up to 10 evaluations, 5 funded, 10 accounts in total per household. Bots and trade copiers are permitted;
opposite or correlated-opposite positions across accounts are banned. After a fifth payout on any account the trader goes to live
review and, when moved live, EVERY simulated account closes (one live account per funded account that had a payout, $0 start).

Operation: one new evaluation a week while fewer than five accounts are alive; the same trades on all of them; evaluation at the
page's sizes or larger, funded at the page's sizes or smaller; every payout taken as soon as it is allowed.

Simulation (`research/programs/hand_prop_sim.py`, 2020-01 → 2026-11-18, every session):
- one evaluation at page sizes passes 53 % (median 16 sessions); a funded account never pays 56 % of the time, pays all five 32 %;
- five accounts: about +$16–20k a year in every period; under a pessimistic open-loss bound +$8–14k;
- with the close-all rule, two years from each start date: median +$39k, 10th–90th +$3.7k … +$49.5k;
- first payout: median 100–150 sessions (5–7 months); about one start in four has none after 12 months.
The start dates share one history and the fills are ideal: treat these as an upper guide, not a forecast.

### Operating choices that held up (192 settings, verified rules, pessimistic bound)

- Every setting was positive in both periods; fine tuning did not carry from 2020–23 to 2024–26, so do not optimise it.
- The one lever that held: **half size once funded** ($65 a flag, $300 on the 10:00 trade) — about +$18–19k a year for five accounts.
- Evaluation size, payout timing and the $1,200 daily limit made no real difference: use page sizes, take the cheaper daily-limit version, request each payout when allowed.
- More than five accounts adds little: five funded is Lucid's cap; keep one or two evaluations in reserve.
- No firm lets a simulated funded account pay indefinitely (Lucid: fifth payout; Tradeify: about three payouts on one account; Elite Trader Funding: possibly after one). Expect payouts in about one month in three to five.

## 6. Not done yet

- Trade copier across accounts (later; Lucid allows it). Until then one account by hand.
- The evaluation's current price (Lucid's site refused the read; $100 assumed).
- Whether the max-loss level is enforced intraday (assumed yes).
- The live program after the fifth payout (not read, valued at zero).
- A forward record: the late-entry rule and the size hints have none; no pad has been seen in a live GO state yet.
