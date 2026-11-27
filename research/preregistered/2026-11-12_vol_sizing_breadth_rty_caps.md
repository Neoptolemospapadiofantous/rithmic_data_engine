# Volatility-managed sizing, mega-cap breadth, the 10:00 hold on RTY / gold, daily caps for book C (pre-registered 2026-11-12)

Founder: "test all" (the four ideas left that use data already on disk). Book C daily series from research/programs/book_clean.py;
hold trades = out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv (R = net / stop). Periods FIT 2011-19, JUDGE 2020-24, RECENT 2025-26.
Program research/programs/more_tests_1112.py → out/more_tests_1112.txt; RTY / GC through edge_lab → out/hold_xmkt/.

V — VOLATILITY-MANAGED SIZING (Moreira & Muir 2017). Each day's book-C P&L × w_t, w_t from the PRIOR session's NQ ATR14 / close
(ATRrel): V1 w = median(ATRrel over the prior 250 sessions) / ATRrel_t ("constant risk"); V2 w = (that ratio)², the variance form; both
capped to [0.25, 3]. Each series and the plain one are scaled to the same 2020-26 daily standard deviation. PASS (per form) if its
Sharpe beats the plain book in FIT, JUDGE and RECENT AND, on one Lucid Flex 50K evaluation sized to $150/day (2020-26 mean), its
blown rate within 60 sessions is lower than the plain book's at the same $/day.
M — MEGA-CAP BREADTH AT 10:00 (XNAS 1-min bars, 2018-05 →: NVDA AAPL MSFT AMZN META GOOGL AVGO TSLA). Breadth = how many of the 8
moved 09:30 → 09:59 close in the hold's direction. HIGH = ≥ 7 of 8. PASS if HIGH R/trade > the rest in 2018-22 AND 2023-26, HIGH is
≥ 30 % of the trades, and the HIGH − rest gap beats the p95 of 1,000 shuffles of breadth across the same trades.
X — THE 10:00 HOLD ON RTY AND GOLD: research/programs/inputs_hold/hold_m1_1000.json with symbol RTY (cost 0.2 pt, $50/pt) and GC (cost
0.1 pt, $100/pt), confirm ES, caches built from Databento RTY.c.0 / GC.c.0 1-min in ET wall-clock epochs. PASS = edge_lab PASS.
(GC's continuous front month is thin — ~60 bars a day — so a GC result is a check only.)
C — DAILY CAPS FOR BOOK C ON A 50K. Legs ordered by entry time each day; after the day's realised P&L reaches +P or −S the remaining
legs are skipped. Grid P ∈ {none, 300, 500, 800} × S ∈ {none, 300, 500} at eval $150/day → funded $50/day (Lucid Flex 50K
first_payout). Choose the cell with the highest P(first payout ≤ 60 sessions) on starts 2020-23; PASS if it beats no caps on starts
2024-26. No rule changes after the run.

## Result 2026-11-12 (after the run; rules unchanged) — out/more_tests_1112.txt, out/hold_xmkt/
V: V1 (constant risk) PASSES by the letter — Sharpe 1.01 / 2.32 / 1.20 vs plain 0.97 / 2.20 / 1.19, eval at $150/day blown 66 % vs
69 % (pass 31 vs 29 %). Small; a sizing tweak, not new money. V2 FAIL (FIT Sharpe 0.91).
M FAIL: breadth ≥ 7/8 on 56 % of hold trades; +0.92 vs +0.56 R (2018-22), +0.59 vs +0.57 (2023-26); gap +0.19 R < shuffled p95 +0.43.
X: RTY FAIL at controls (198 trades, +0.83 pts/trade, t 0.82; random direction beaten 81 %); GC 0 trades — GC.c.0 1-min has ~60 bars a
day, not testable with this data.
C FAIL. CORRECTION, recorded honestly: the first run skipped later legs on the cumulative P&L of EARLIER-ENTERED legs whether or not
they had exited — a look-ahead that showed loss stop $300 at 75 % / 71 % vs 61 % / 50 %. The pre-registration says REALISED P&L; fixed
to count only legs exited before the next leg's entry (scale-out exit time from its own path). With that, no cell beats no caps on
2024-26 starts (loss $300: 49 % on 2020-23, 60 % on 2024-26; chosen cell on 2020-23 = no caps).
