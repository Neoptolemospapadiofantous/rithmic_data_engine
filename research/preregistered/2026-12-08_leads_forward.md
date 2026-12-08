# Forward record of the 2026-12-08 leads — pre-registered 2026-12-08, before any forward data

Founder 2026-12-08: "from all the data which one should we implement. the rest add to forward testing".
Nothing from 2026-12-07/08 passed its test, so nothing is implemented. Three things go on a forward record, counted ONLY on sessions
after 2026-12-08 (trades of 2026-12-09 on). Source: the refreshed lists (`scripts/trade_lists_refresh.sh`), read by
`research/programs/leads_forward.py` nightly → `data/leads_forward/{flags.csv,books.csv,report.md}`. Read-only; never changes the bot.

## 1. Straight 30-minute path before a flag (calm_ema_flags.txt: pooled +0.43 R, failed the bar)
Each new arm F flag is tagged STRAIGHT-30 exactly as in calm_ema_flags.py (class = above the 75th percentile of the previous 250 flags).
Judged ONCE, when 40 flags in the STRAIGHT class have accumulated (about 160 flags, roughly 9-10 months):
PASS if STRAIGHT mean R > 0, STRAIGHT mean R − REST mean R > 0 and Welch one-sided p < 0.10. Anything else = closed.
Recorded, not judged: the same tag at 90 minutes.

## 2. The "best in both periods" funded book (funded_book_search.txt, picked in hindsight)
ALT = flags 1, 10:00 hold 2, cascade 1, weak 2, gap retest 2, ES 10:00 hold 1, ES gap retest 2 (micros) against PLAN = flags 1, hold 2,
cascade 1, weak 1, gap retest 1. Daily closed $ of each (1 tick + $5 a contract), cumulative, worst run.
Judged ONCE on 2027-12-08: PASS if ALT's total is higher than PLAN's by ≥ $2,000 AND ALT's worst run is not deeper than $2,000
(the account's drawdown). Anything else = closed. A pass still needs the opposite-side check of NQ and ES legs before any use.

## 3. Gap retest fading (2025 +676, 2026 +528 net points against ~2,000 a year before) — a watch, no verdict
Rolling 12-month net points of the gap retest at 0.75 points cost, printed in the report; flagged when under +500.

No rule, size or config changes on these records before their dates. Program research/programs/leads_forward.py.
