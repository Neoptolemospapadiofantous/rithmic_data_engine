# 2026-11-03 — a 3-trades-a-day book from time-separated setups, judged on the Lucid Flex 50K account

Written BEFORE the run. Founder: "we need 3 trades a day". Ledger: stand-alone multi-trade ideas (flags, pullbacks, order-flow scalps,
1-3 scalps a day) failed; the passing setups take the same direction 69-100 % of shared days. This builds the book from setups in three
DIFFERENT time slots and asks whether trading all three beats book M on the account. Program `research/programs/three_a_day.py`.

## Slots (walk-forward trade files, today-size via 307 / ATR, real cost 1.36 + 0.5 on stops at each day's price)
A morning (≤ 1 trade): the first of the 10:00 pair (pdm_mom / pdm_gap at 1R), so_cascade, gap_or_retest (take/skip model days).
B 11:30: eu_close_cont (VIX-fall days, as in the plan's earlier leg).
C afternoon: late_hv_pool (14:00 continuation else 15:30 vol-control short).
At most one trade per slot → 0-3 trades a day. Trades in different slots may overlap in time; the day's loss limit is applied in entry
order on realised P&L + each trade's own worst open loss (an approximation that ignores two open losses at once).

## Books compared on Lucid Flex 50K (rules and DLL fix as payout_levers_flex.py; eval then funded; start every 5th session; 12 months)
M (the plan): eval 3 MNQ first-of(pair, cascade, weak) / funded 2 MNQ gap retest 0.75R.
3A-2/2: all three slots in eval and funded at 2 MNQ each. 3A-3/2: slots at 3 MNQ in eval, 2 MNQ funded. 3A-eval: 3 slots in eval
(3 MNQ), book M's funded leg.
Also reported per book: trades a day, PF and win rate per trade and per day, daily P&L correlation between slots, max drawdown at 1 MNQ.

## Read (fixed now)
A 3-a-day book is RECOMMENDED only if, at edge kept 50 %, in both 2019-24 and 2025-26 it raises P(paid ≤ 3 months) or lowers never-paid
by ≥ 5 points versus book M without lowering EV, and the zero-edge control does not show the same gain.

## Results (appended after the run)
Run 2026-11-03 ~09:50 ET as written. Output `research/programs/out/three_a_day.txt`.

**NOT RECOMMENDED — the 3-a-day book is worse than book M on the account.**
- It rarely gets 3: 2011-24 sessions with 0 / 1 / 2 / 3 trades = 7 / 59 / 29 / 6 %. Per trade PF 1.13 (+5.9 pts at 1 MNQ), per day PF 1.15.
- The slots are partly the same bet: cascade vs 11:30 continuation same-sign outcome 76 %, P&L correlation +0.58.
- Lucid Flex 50K at edge kept 50 % (≤3 mo / never / EV): book M 34 / 32 / +460 (2019-24), 53 / 22 / +427 (2025-26);
  3-a-day 2/2: 29 / 54 / +455 and 19 / 81 / −134; 3/2: 27 / 69 / +217 and 19 / 81 / +29; 3-a-day eval with M's funded leg: 21 / 51 / +146 and
  36 / 56 / +159. More trades a day = more variance against a $2,000 trail, and the extra trades carry less edge than the first one.
