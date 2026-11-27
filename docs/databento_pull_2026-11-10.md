# Databento pull — 2026-11-10

Founder: "do a full list of what we need and use this api key from new databento account to pull exactly what we need" → confirmed
"Yes, all 12 ($101.42)" of the account's $125 free credit. Prices from Databento's free `metadata.get_cost` call. Batch jobs, CSV +
zstd, pretty prices/timestamps, symbols mapped. The API key is NOT stored in the repo (passed in the shell environment only).
Files: `/media/theone/381C48C51C48803C/databento_20261110/<name>/` (job ids in `jobs.tsv`, progress in `download.log`).
Batch files stay downloadable from Databento for 30 days.

| name | data | for | price |
|---|---|---|---|
| nq_c1_1m, es_c1_1m | NQ.c.1 / ES.c.1 1m bars 2010-06 → 2026-11 | index-rebalance closes (quarterly third Fridays — our .c.0 caches have no RTH there) | $4.86 + $7.44 |
| zn_1m | ZN.c.0 1m bars 2010-26 | bonds leading NQ | $15.60 |
| nq_opt_stats | NQ.OPT statistics 2010-26 (open interest + settlement per strike per day), monthly files | option walls, gamma | $41.43 |
| nq_opt_defs | NQ.OPT definitions 2010-26 (strike, expiry, call/put), monthly files | reading the statistics | $11.81 |
| nq_1m_hole, es_1m_hole | NQ.c.0 / ES.c.0 1m bars 2026-03-19 → 09-22 | the six-month hole in data/edge_lab/cache (2026-03-20 → 09-18) | $0.66 + $0.66 |
| nq_bbo1m_hole | NQ.c.0 bbo-1m, same hole | book_1m continuity | $0.24 |
| nq_trades_outage | NQ.c.0 trades 2026-11-09 → 11-10 11:50 UTC | the collector outage (abk books fighting the feed) | $0.83 |
| nq_bbo1m_2010_23 | NQ.c.0 bbo-1m 2010-06 → 2023-03 | 13 more years of top-of-book for book tests | $6.00 |
| gc_1m | GC.c.0 1m bars 2010-26 | uncorrelated-market research (Rithmic history had 2018-21 only) | $0.92 |
| rty_1m | RTY.c.0 1m bars 2017-07 → 2026-11 | second confirmation market | $10.98 |

Not bought: QQQ options (OPRA statistics $393, daily bars $1,261), ES options ($68.60), NQ ticks for the whole hole ($59), CL / YM 1m (~$20 each).
Note: the account already showed three finished XNAS (Nasdaq equities) batch jobs dated 2026-11-10 that this session did not submit.

## Tests this unlocks (to pre-register before any outcome is read)
1. Index-rebalance close (T1 of 2026-11-10_flows_spread.md, was NOT TESTABLE).
2. ZN → NQ lead / bond-move conditioning at 1m.
3. NQ option walls: largest call / put open-interest strikes as levels (touch odds vs blank prices, pin/repel), and dealer-gamma sign
   (from settlement-implied gamma × OI) vs range and intraday momentum/reversal.
4. Re-run the 2025-26 leg of today's verdicts with the hole filled (arm F, launch sim) — NQ + ES caches.
5. Book imbalance tests on 2010-2023 (bbo-1m) — the "book with the flag" check on arm F's full history.
