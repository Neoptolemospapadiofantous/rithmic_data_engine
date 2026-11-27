# False-discovery audit of the passing set + the 10:00 hold checks (pre-registered 2026-11-12, before any run)

Founder 2026-11-11: "what else can we test to get more edge. We check for overfitting and … false positives" → "sure test those".
Program research/programs/fd_audit.py → out/fd_audit.txt; research/programs/hold_checks.py → out/hold_checks.txt;
edge_lab spec research/programs/inputs_hold/hold_m1_1000.json → out/hold_edge_lab/.

## Part F — audit
Universe U (daily $ per 1 contract after $5, 2011-01 → 2026-11, hole-filled data as stored in data/readiness/reports/*__full.wf_trades.csv
= edge_lab walk-forward trades, one per strategy per day): the 18 readiness strategies (NQ $20/pt − 0.25 pt; es_* $50/pt − 0.10 pt) +
M10 and WV (daily_target_book entries, as path_to_300.py) + HOLD (10:00 side, 0.15 ATR stop + break-even, 2026-11-11 test A cell).
F1 era stability: mean and t per era 2011-15 / 2016-20 / 2021-24 / 2025-26 (count of positive eras).
F2 Harvey-Liu-Zhu: per-trade t ≥ 3.0 over 2011-26.
F3 program-wide multiple testing, m = 1,106 (the ledger count): Holm-Bonferroni at 5 % and Benjamini-Hochberg at q 10 %, one-sided p
from the per-trade t, the other ledger tests assumed p = 1 (the most lenient assumption for the ones we test here).
F4 Deflated Sharpe (Bailey & López de Prado 2014) on daily returns, N = the ledger's test count of the strategy's family (opening drive /
morning momentum 93, buying weakness 36, calendar 65, flags 198, chart patterns 139), trial-Sharpe variance = the variance of the daily
Sharpes across U. Survive if DSR ≥ 0.95.
F5 White Reality Check and Hansen SPA over U on daily returns (stationary bootstrap, mean block 10 days, 2,000 draws, H0: best mean ≤ 0);
Romano-Wolf StepM at 5 % for which strategies survive individually.
F6 PBO by CSCV (S = 16 blocks of the daily matrix, criterion Sharpe): pick the best in-sample, its out-of-sample rank → PBO.
VERDICT per strategy: KEEP = F2 and F4 and StepM survive and ≥ 3 of 4 eras positive; WATCH = 2 or 3 of those 4; DROP = 0-1.

## Part H — the 10:00 hold (candidate cell from 2026-11-11 test A: 0.15 ATR stop + break-even)
H1 ES: the same rule on ES's own side / ATR (cost 0.10 pt, $50/pt). PASS if net > 0 in FIT 2010-19, JUDGE 2020-24, RECENT 2025-26 and
t ≥ 2 in JUDGE. Also reported: the plain cell.
H2 edge_lab rebuild (independent code): scalp_m1_1000's 10:00 side rule, stop s × ATR (s 0.15 / 0.25), break-even b R (0 / 1), target
50 R (= hold), flat 15:55, ES confirm, controls 400 seeds at 99 %. PASS = edge_lab verdict PASS; its stage reached is reported.
H3 scale-out at 2 MNQ ($2/pt, 0.91 pt a contract): common stop 0.15 ATR; contract 1 takes +15.25 pts, then contract 2's stop moves to
entry and it holds to 15:54. Compared with 2 MNQ of the $300 plan (+15.25 / −30) and 2 MNQ of the hold. PASS if the scale-out's
2020-26 max drawdown ≤ the hold's AND its $/yr ≥ the plan's in JUDGE and RECENT.
H4 prop (information): Lucid Flex 50K evaluation (payout_in_a_month plan lucid_flex_50k) from every 3rd session 2020-26, per form:
pass / fail / still open after 60 sessions, using each day's worst open P&L as the intraday low.
No rule changes after the run.

## Part W — day-type models found online (web search 2026-11-12; already in the ledger and NOT re-run: Zarattini noise-area momentum
(2026-11-11, same edge as the morning momentum), Zarattini 5-min ORB, Gao / Baltussen last half hour, Mesfin MNQ papers, IB narrow,
HMM-type features ≈ the failed GBM day-type model). Program research/programs/web_daytype.py → out/web_daytype.txt. NQ 1m, $5, 1 NQ.
W1 Crabel NR4 / NR7 / inside day (pre-open, from prior RTH ranges): (a) DESCRIPTION — today's range / ATR and the share of TREND days
(session_stories rules) on NR days vs other days; (b) TEST — does the 10:00 hold (H's 0.15 ATR + break-even) earn more on NR7-or-NR4 days
than on the rest? PASS if NR-day $/trade > rest in FIT, JUDGE and RECENT and the NR-day mean has t ≥ 2 in JUDGE.
W2 Dalton open types at 10:00 from the first 30 min (ATR-scaled): OPEN TEST DRIVE = probes ≥ 0.1 ATR to one side of the open, then the
10:00 close is ≥ 0.2 ATR on the other side; OPEN REJECTION REVERSE = the first 15 min go ≥ 0.2 ATR one way, the 10:00 close is back
through the open. Trade each in the direction of the 10:00 close (the "drive" after the test / rejection), enter the 10:00 open, stop
0.15 ATR + break-even, hold to 15:54. Control: coin side on the same days (200 seeds). PASS per type if net > 0 with t ≥ 2 in FIT and
JUDGE, RECENT > 0, above the coin p95 in JUDGE.
W3 Liu & Tse overnight return → last half hour: sign(overnight return = 09:30 open − prior 16:00 close) traded 15:30 open → 15:59 close.
PASS if net > 0 with t ≥ 2 in FIT and JUDGE and RECENT > 0.

## Result 2026-11-12 (after the run; rules unchanged) — out/fd_audit.txt, out/hold_checks.txt, out/hold_edge_lab/, out/web_daytype.txt
F: Holm at m 1,106 keeps 4 — HOLD (t 4.49), gap_or_retest, cascade_noon, M10 (t 4.0). BH q 10 % adds so_cascade, es_cascade,
es_gap_or_retest, scalp_m1_1000, gap_breakout, flag5_trend, bdh_opt. VERDICT KEEP (all four of t ≥ 3, DSR ≥ 0.95, StepM, ≥ 3/4 eras):
HOLD, gap_or_retest, cascade_noon, M10, so_cascade, es_cascade, es_gap_or_retest, gap_breakout. DROP: ema_cross_vwap. WATCH: the rest
(strong_open DSR 0.69, weak_day_long / monday_long t < 3). Reality Check p 0.0005, SPA p 0.001. StepM keeps all 21, but it controls
error only over these 21 survivors (its threshold falls as names are rejected) — the program-wide view is Holm / BH. PBO 0.743: inside
this set, the best in-sample Sharpe ranks below the median out of sample 74 % of the time — choose by robustness, weight equally, never
size up the current leader. Eras: most legs earn little in 2011-15 in dollars (small ATR), so dollar era means flatter the recent years.
H1 PASS (ES +$11 / +$176 t 2.46 / +$434). H2 PASS — edge_lab all 5 gates (OOS 468 trades +18.9 pts, PF 2.14, t 4.60, controls 100 %,
robustness 7/7 incl. ES confirm and entry 1 bar late) at a 1.0-pt cost; BUT era 2010-18 only +1.83 pts/trade and 2011-17 ≈ flat: the
hold earns in the high-volatility NQ of 2018-26. H3 PASS: scale-out $1,782 / $933 a year (plan $680 / $389) with max DD $1,749 (hold
$2,375) at 2 MNQ, win 79 %. H4 (info): 60-session Lucid Flex eval at 2 MNQ — plan 0 %, hold 2.7 %, scale-out 0 % passes, 0 % fails:
~10 trades in 60 sessions cannot make $3,000 at 2 MNQ; the hold is a funded-account leg, not an evaluation driver.
W1 PASS by the letter (hold on NR4/NR7 days +$59 / +$536 / +$626 vs +$48 / +$508 / +$364; RECENT n 14) — the gain is small and NR7 days
are SMALLER than average (0.85-0.92 vs 1.05-1.08 ATR, fewer trend days in 2010-19 and 2025-26): no range expansion on NQ; not used.
W2 FAIL (test drive +$16 / +$105 / −$355; rejection reverse negative everywhere). W3 FAIL (−$3 / −$21 / −$14).

## Addendum 2026-11-12 (same rules, corrected data) — out/fd_audit_filled.txt
The first run read data/readiness/reports/*.wf_trades.csv, which were built on the cache WITH the 2026-03-20 → 09-18 hole (six months of
2026 missing for the edge_lab legs; M10 / WV / HOLD were already on the filled cache). Re-run on the hole-filled reports
(/media/…/edge_lab_filled/out_filled/reports): Holm at m 1,106 keeps HOLD, gap_or_retest, M10. KEEP (all four checks): HOLD,
gap_or_retest, M10, es_gap_or_retest, gap_breakout. cascade_noon, so_cascade, es_cascade fall to WATCH (Deflated Sharpe fails with the
weak 2026 months in). scalp_m1_1000, monday_long, weak_day_long, strong_open, dir_market, pat_3bar, es_weak_day, ema_cross_vwap DROP
(StepM fails). This addendum supersedes the first verdict table.
