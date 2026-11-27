# Gates on the 10:00 hold and book C: volatility, order flow, weekday / events (pre-registered 2026-11-12, before any run)

Founder: "test all. we have to find some around with what we have". Trades: the edge_lab walk-forward trades of the hold
(out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv, 468) and of book C's six edge_lab legs (data/readiness/reports/<leg>__full.
wf_trades.csv: gap_or_retest, cascade_noon, so_cascade, gap_breakout, es_cascade, es_gap_or_retest). Unit = R = net_pts / stop_pts
(era-fair; the dollar results flatter recent years because ATR is 10× larger). Periods: FIT 2011-19, JUDGE 2020-24, RECENT 2025-26.
Program research/programs/hold_gates.py → out/hold_gates.txt.

G1 VOLATILITY — three fixed gates, all known before the trade (no fitting): (a) prior VIX close ≥ 18; (b) ATR14 / prior close ≥ its own
trailing 250-session median; (c) ATR14 / ATR100 ≥ 1.0 (volatility rising). For the hold and, separately, the pooled book-C trades:
PASS per gate if kept R/trade > skipped R/trade in FIT, JUDGE and RECENT, the skipped trades' mean R ≤ 0 in at least 2 of the 3
periods, and the kept trades hold ≥ 85 % of the total R over 2011-26. Also shown: the hold's R per year 2011-17 with and without each gate.
G2 ORDER FLOW (NQ, sessions with aggressor volume, 2023-03 →): delta = Σ(buy − sell volume) over 09:30-09:59; AGREE = sign(delta) =
the trade side. Hold only. PASS if agree R/trade > disagree in 2023-24 AND 2025-26, the agree mean has t ≥ 2 over 2023-26, and agree is
≥ 40 % of the trades. Control: delta signs shuffled across the same days (1,000 seeds) — the agree − disagree gap must exceed the p95.
G3 WEEKDAY / EVENTS (description + skip candidates): hold and book C R/trade by weekday and on CPI / NFP / PPI / FOMC / mega-cap
earnings days (edge_lab cache releases.csv, fomc.txt, inputs_earnings). A SKIP CANDIDATE needs mean R < 0 with t ≤ −2 in BOTH 2011-19
and 2020-26 (n ≥ 20 each). Several cells: a candidate is not a rule until it holds forward.
No rule changes after the run.

## Result 2026-11-12 (after the run; rules unchanged) — out/hold_gates.txt
In R the hold is +0.110 / +0.762 / +0.621 per trade (FIT / JUDGE / RECENT): the "flat 2011-17" read was mostly the small dollar scale;
by year 2011-17 it is still mixed (−3.1, +1.8, −4.7, +4.7, −6.3, +0.2, −2.2 R).
G1 FAIL, all three gates, both books: on the hold the SKIPPED trades are positive in every period (VIX < 18: +0.20 / +0.79 / +0.92 R vs
kept −0.23 / +0.75 / +0.08); none removes the 2011-17 losses without removing more of the gains. Book C: ATR/price and rising ATR help
2011-19 (+0.06 vs 0.00 R) and reverse in 2025-26. The hold is NOT a volatility bet that a gate can time.
G2 FAIL: the 09:30-09:59 aggressor delta agrees with the hold's side on 97 % of trades (it is the same information as the side rule);
3 disagreeing trades — no test possible beyond that.
G3 INFO: no skip candidate. Book C FOMC days −0.335 R (t −3.3) 2011-19 but −0.010 since 2020; hold on earnings days +0.82 / +1.52 R.
