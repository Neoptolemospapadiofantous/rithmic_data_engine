# The funded book chosen for account cash — pre-registered 2026-12-08, before any run

Founder 2026-12-08, after "a few hundred dollars a month per account": "there must be a better way" → "test 3" (a better strategy).
Not yet asked: of the seven trades that passed the pipeline (flags, 10:00 hold, cascade, weak-day, gap retest, ES 10:00 hold, ES gap
retest), which mix and micro sizes give the most CASH from a Lucid Pro 50K, chosen on early years and judged on later ones. The current
plan (flags 1, hold 2, cascade 1, weak 1, gap retest 1) was set by judgement; the two ES trades were never in it.

Setup: `prop_pipeline` rules and `lists(live=True)`, 1 tick slippage + $5 a contract, fee $103.20, evaluation = flags at 2 NQ (unchanged),
12 months from each start, account rebought the next session, no money limit. Program uses a fast copy of `run_pipeline`; it must
reproduce `run_pipeline` exactly on the current plan for 60 starts or the run is INVALID.

Search: every book with each of the seven trades at 0, 1 or 2 micros (2,186 books, the empty one excluded).
- CHOOSE on starts 2021-11-26 → 2022-12-31 (their 12 months end by 2023-12): the book with the highest median 12-month net; ties → mean.
- JUDGE on starts 2024-01-01 → one year before the lists end. Nothing from the judging period is used to choose.

## Judged: ONE book (the chosen one) against the current plan, on the judging starts
PASS only if ALL hold:
1. median 12-month net higher by ≥ $1,000 and mean higher;
2. first cash ≤ 6 months not lower;
3. 10th-percentile net not lower;
4. mean net higher at 2 ticks slippage too;
5. its rank among all 2,186 books on the judging starts (by median net) is in the top quarter — a chosen book that is ordinary later is luck.
Printed, not judged: the top 10 on each period, how often each trade and size appears in the choosing period's top 50, the best book on
the judging period (hindsight ceiling), the current plan's rank on both periods.

Known limits: judging starts overlap (about two independent years); open loss inside a trade and the live move are not modelled; Lucid
bans opposite positions in correlated contracts, so an NQ trade and an ES trade on opposite sides at once would have to be blocked — the
lists carry no sides here, so that conflict is NOT modelled and a passing book with ES legs needs that check before use.

VERDICT: PASS / FAIL. Program research/programs/funded_book_search.py → out/funded_book_search.txt. Read-only; nothing changes the bot.
