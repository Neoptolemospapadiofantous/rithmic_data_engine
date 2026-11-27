# 2026-11-03 — the 18:00 → 07:30 ET Globex long through prop accounts (founder: "test the overnight globex long on prop accounts")

Written BEFORE the run. time_of_day_grid.py (2026-10-31) found one cell that clears the luck bar: long at the 18:00 ET open, out
at 07:30 ET (t 4.70, +9.1 pts/night at today's vol, 58 % win, 12/16 years). It was never run through a prop account. It opens and
closes inside one prop trading day (18:00 → 17:00 ET) and is flat long before 16:45 — legality still to be confirmed with each firm.

Data: NQ 1m cache (data/edge_lab/cache/NQ.csv), trading days 2011-01 → 2026-10. Entry = open of the first bar 18:00-18:04 ET,
exit = open of the first bar 07:30-07:34 ET (no trade if either is missing). MAE/MFE = bar lows/highs between them.
Size = floor(Q × 307 / ATR14) MNQ, min 1, Q ∈ {1, 2, 3, 4} (ATR14 = 14 prior RTH high−low, known at 18:00). History is in points
scaled ×307/ATR (today's volatility). Cost per MNQ round trip: (A) 1.5 pts at TODAY's price, (B) 1.5 pts at THAT DAY's price
(= 1.5 × 307/ATR today-points; the honest-cost view, ledger 2026-10-31) — B is the headline. Stop variants: none, 0.5 ATR, 0.25 ATR
(stop fills 0.75 pt beyond). The daily loss limit acts as a stop (flatten at the limit + 0.75 pt).

Accounts (rules as in the 2026-11-02 records):
- Tradeify Growth 25K: eval $1,500 target, $1,000 trail (EOD and intraday both run), DLL $600 (pause / fail both run), $59 eval;
  funded: same trail locking at start+100, payout when balance ≥ $26,500 + 5 days ≥ $100 + best day ≤ 35 % of cycle profit,
  amount min($1,000, 50 % of profit), $250 min.
- Lucid Flex 50K (plan config): eval $3,000 target, $2,000 EOD trail, 50 % consistency, soft DLL $1,200, $90.30;
  funded: EOD trail locking at start+100 once closing > +$2,100, 5 days ≥ $150, payout 50 % of profit, min $500, cap $2,000, × 0.9.
- Lucid Flex 25K: eval $1,250 target, $1,000 EOD trail, 50 % consistency, soft DLL $600 (assumed), price assumed $60;
  funded: trail locks at +100 once closing > +$1,100, 5 days ≥ $100, 50 % of profit, min $500, cap $1,000, × 0.9.
Starts every 5th trading day 2012-01 → 2025-10 (12 months follow-up), budget $300 of re-buys within the window.

## Bar (fixed now)
A configuration is worth building only if, on cost B and in BOTH 2012-24 and 2025-26 start groups: P(first payout ≤ 3 months) ≥
the current plan's honest figure for the same product (≈ 1 in 3 on $300), budget lost ≤ 50 %, and EV per start > 0.
Otherwise it is a funded-account side leg candidate at most (it never collides with the day-session legs: flat by 07:30).

## Results (appended after the run)
Run 2026-11-03 as written: 3,875 nights 2011-01 → 2026-10-16; full table `research/programs/out/overnight_long_prop.txt`.

**FAILS the bar. Not worth building as a stand-alone prop strategy.**

The trade itself, after cost: at TODAY's cost (A) +8.6 / +9.5 / +3.9 pts a night (2011-18 / 2019-24 / 2025-26), t 4.53. That matches
the grid. At THAT DAY's cost (B), 2011-18 is −1.4 a night (53 % win) and overall t 1.53, below the luck bar. In 2011-18 the drift
was ~1.3 raw points a night, and costs ate it. The grid's t 4.70 was the ATR-scaled cost view (ledger 2026-10-31). The drift is real
since 2019 (+8.2 at real cost). A night's open loss is large: median −64 pts, 1 in 10 nights −201, 1 in 100 −419, worst −1,966
(today's vol).

Accounts, cost B, $300 of re-buys, 12-month window (≤3-month first payout / budget gone / EV per start). Each row is one product
at its best size or stop:
| config | 2012-18 | 2019-24 | 2025-26 |
|---|---|---|---|
| Lucid Flex 50K, eval 2 / funded 1 MNQ, no stop | 4 % / 74 % / +$5 | 18 % / 57 % / +$162 | 41 % / 45 % / +$511 |
| Lucid Flex 50K, eval 4 / funded 2, 0.5-ATR stop | 19 % / 79 % / −$64 | 31 % / 66 % / +$109 | 34 % / 66 % / +$511 |
| Lucid Flex 25K, eval 2 / funded 1, no stop | 14 % / 74 % / +$62 | 26 % / 63 % / +$69 | 43 % / 50 % / +$176 |
| Tradeify Growth 25K, EOD trail, DLL = stop, eval 4 / funded 1, 0.5-ATR stop | 6 % / 83 % / −$3 | 23 % / 68 % / +$320 | 50 % / 50 % / +$805 |
| Growth 25K, INTRADAY trail (MFE-first), any size ≥ 2 | ≤ 5 % / ≥ 89 % / negative | | |
| Growth 25K, DLL touch = FAIL | 1-2 % / 97-98 % / −$250 | | 16 % / 84 % |

- Intraday trailing kills a 13-hour hold: the overnight high lifts the floor and the later dip breaches it. This is the conservative
  order (high first), but on a hold this long it is often the true order.
- If touching the $600 DLL fails the account, it fails almost every time.
- The 2025-26 group is ~66 overlapping starts over one market path (2025), so it is not independent evidence.
- In every group 45-98 % of the $300 budget is lost, and EV is ≈ 0 before 2019.

Against the current plan (≈ 1 in 3 within 3 months on $300, ledger 2026-11-02): no better in 2019-24, worse before. As a side leg it never
collides with the day-session legs (flat by 07:30), but a −200-point night on 2+ MNQ costs about half of a $1,000 trail before the day
session opens. Keep it as paper/research. Do not add it to the eval phase.
