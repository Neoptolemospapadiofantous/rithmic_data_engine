# Futures open interest and top-of-book depth — the two untouched datasets on disk (pre-registered 2026-11-12, before any run)

Founder: "we want to find the extra edge". Ledger check: NQ futures statistics (open interest, volume, settlement — nq_fut_stats) and
NQ bbo-1m 2010-06 → 2023-02 (nq_bbo1m_2010_23) were bought 2026-11-10 and never used for a direction / gate test. "Go with the money":
open interest says whether yesterday's move was NEW positions or positions CLOSING. Program research/programs/oi_depth_tests.py →
out/oi_depth_tests.txt. Hold trades = out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv, R = net / stop. NQ 1m cache, 1 NQ, $5.

Open interest known before day D's 09:30: for every NQ outright, its latest published OI (stat_type 9) with ts_recv before D 09:30 ET;
a contract whose latest record is > 5 calendar days old is dropped (expired); TOTAL OI = the sum. ΔOI = TOI(D) − TOI(previous session);
ΔP = the prior RTH close − the one before. Days inside the quarterly roll window (roll Thursday − 3 … third Friday + 3 calendar days) are
excluded from every OI test. Classes: NEW LONGS ΔP > 0 & ΔOI > 0, SHORT COVERING ΔP > 0 & ΔOI < 0, NEW SHORTS ΔP < 0 & ΔOI > 0,
LONG LIQUIDATION ΔP < 0 & ΔOI < 0.
O1 GATE on the hold: AGREE = the hold's side is long after NEW LONGS or short after NEW SHORTS. PASS if agree R/trade > the rest in
2011-19, 2020-24 AND 2025-26, agree ≥ 25 % of trades, and the gap beats the p95 of 1,000 shuffles of the class across the same trades.
O2 STANDALONE: long the 09:31 open → 15:55 after NEW LONGS, short after NEW SHORTS, no trade otherwise, no stop. PASS if net > 0 with
t ≥ 2 in 2011-19 and 2020-24, 2025-26 > 0, and above the coin p95 (same days, 200 seeds) in 2020-24. Also reported (description):
all four classes' next-day 09:31 → 15:55 mean.
O3 BIG ΔOI: same as O2 restricted to |ΔOI| ≥ its trailing 250-session 80th percentile. Same PASS terms.
D1 DEPTH GATE on the hold (2011-01 → 2023-02): depth = mean(bid_sz_00 + ask_sz_00) over the 09:30-09:59 one-minute snapshots; THIN = below
the 33rd percentile of the prior 60 sessions. PASS if thin R/trade > the rest in 2011-16 AND 2017-23, thin ≥ 20 % of trades, gap > the
shuffle p95 (1,000). No rule changes after the run.

## Result 2026-11-12 (after the run; rules unchanged) — out/oi_depth_tests.txt
O1 FAIL: the hold after prior-day NEW MONEY on its side is WORSE in all three eras (−0.141 vs +0.206, +0.506 vs +0.815, +0.325 vs
+0.580 R; agree 29 %); the gap −0.31 R is inside the shuffle range (p95 +0.34, symmetric), so the reverse is not a finding either.
O2 FAIL (−$23 / −$62 / −$179 a trade). O3 FAIL (−$106 / +$147 / −$352). Description: no OI class has a next-day mean with |t| ≥ 2 in
any period. D1 FAIL: thin-book days −0.17 vs +0.01 R (2011-16), +0.96 vs +0.58 R (2017-23); gap +0.03 R vs shuffle p95 +0.40.
