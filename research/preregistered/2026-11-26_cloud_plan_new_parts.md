# The cloud session's test plan — only the parts the ledger has not run (pre-registered 2026-11-26, before any run)

Founder: "run only the new parts", after the cloud session "Macro edge detection for NQ" (claude.ai/code session_01QNjfz2…; its spec
and to-do files were never committed, so this map is made from the conversation itself: 34 filter tests on 10:00 momentum / flags /
cascade + 12 first-20-minute tests).

## Map: the plan's themes → ledger (closed = not re-run)
- VIX level / change / percentile, ATR regime, realized-vol regime: closed on all three (hold_gates, flag_regimes, flag_regime, quant tier list, HAR).
- VIX term structure on the cascade and the weak-day long: closed (2026-10-16_vix_term_structure). On the 10:00 hold and the deployed flag list: NEW → V1, V2.
- Dealer gamma / option walls: not testable or not run for lack of history (rows 684, 738). Not here.
- Credit (HY OAS, HYG intraday), USDJPY, CTA levels, leveraged-ETF close, pension rebalance direction: no intraday data on disk / closed as free-data proxies (testB_freedata, mass_crossmarket, starnet_open_items). Not here.
- Event days CPI / NFP / PPI / FOMC / earnings: closed on all three. Option-expiry days: closed on the cascade only → NEW on the hold and flags (C1, C2).
- 10:00 release days: cascade closed (test_f_news10); ISM-day break closed (backlog_batch2 B3). On the 10:00 hold as a split: NEW → C4 (ISM days derived = 1st and 3rd session of the month; no release calendar on disk).
- Month-end / turn of month: closed as stand-alone anomalies; as a split of the three lists: NEW → C3.
- 10-year note agreement, megacap agreement: closed on the flags (flags_outside_info F1-F3). On the hold and the cascade: NEW → X1-X4.
- 50- / 200-day average, 20-session trend, gap, prior-day reads, weekday, time of day, path / straightness, levels, order flow: closed.
- First 20 minutes → the day's RANGE: closed (range forecast, HAR). → trend vs chop day: described at 10:00 / 10:30 (row 256), trend-day prediction FAIL. → direction: "the drive continues" (backlog B2), 09:50 direction + flags FAIL (allflags_0950_trail), last half hour FAIL.
  A coded OPEN TYPE at 09:50 and opening volume as a filter on each setup: NEW → O1-O4, plus a description of the 15 / 20 / 30-minute windows.

## Data
Hole-filled NQ 1-minute cache; Cboe VIX / VIX3M / VIX9D daily closes (prior close only); ZN 1-minute (2010 →); 8 megacap stocks
1-minute (2018-05 →). Trade lists, results unchanged: HOLD = out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv (10:00 momentum hold),
CASC = edge_lab_filled so_cascade__full.wf_trades.csv, FLAGS = out/flags_abkcfg_trades_filled.csv (deployed arm F rule).
R per trade = (gross points − 0.25) / stop distance. Periods P1 2010-19, P2 2020-26, L2 2024-11-06 → (megacap reads: P1 2018-05 → 2022, P2 2023 →).

## Reads (each = a class known before the entry, kept vs the rest of the list)
Opening 20 minutes 09:30-09:49 (only trades entered at 09:50 or later). range20 = its high − low, pos = where 09:49 closes in it,
dir20 = sign(09:49 close − 09:30 open), DRIVE = close in the far quarter on dir20's side AND no bar 09:40-09:49 trades through the
09:30 open.
- O1 DRIVE with the trade · O2 DRIVE against the trade · O3 opening volume high (first-20 volume ÷ its mean of the 20 sessions
  before; top third, cut on the list's P1 trades) · O4 opening range wide (range20 ÷ ATR14; top third, cut on P1).
Volatility curve at the prior close: V1 VIX ÷ VIX3M ≥ 1 · V2 VIX9D ÷ VIX ≥ 1 (2011 →).
Calendar: C1 option-expiry Friday (3rd Friday) and the next session · C2 expiry week · C3 month-end (last 2 sessions + first of the
month) · C4 ISM days (1st and 3rd session of the month).
Other markets at the minute before entry (HOLD and CASC only): X1 ZN with the trade since 09:30 (≥ 1/64) · X2 ZN against ·
X3 megacaps STRONG (≥ 75 % of the stocks on the trade's side of their own 09:30 open) · X4 megacaps WEAK (≤ 37.5 %).
38 reads: FLAGS 10, HOLD 14, CASC 14.

## Verdict per read — FILTER candidate needs all, else FAIL
1. ≥ 30 kept trades and ≥ 30 rest trades in P1 and in P2.
2. kept − rest has the same sign in P1, P2 and L2.
3. P1: two-sided random-drop p (3,000 draws, seed 20261126) ≤ 0.05 after Holm over the list's reads.
4. P2: same test, p ≤ 0.10.
A candidate is "take only" when kept is better, "skip" when kept is worse. Forward only; no rule change from this run.

## Printed without a verdict (first 20 minutes, day level, no setup)
For windows of 15 / 20 / 30 minutes: share of DRIVE days; trend-day share (|close − open| ≥ 0.6 × the day's range) on DRIVE vs
other days; day range ÷ ATR14 on wide-open vs other days; the move from the window's end to 15:55 in the window's direction
(points after 0.25, t) on DRIVE days and on all days, P1 / P2.

Program research/programs/cloud_plan_new_parts.py → out/cloud_plan_new_parts.txt. One run (SMOKE=1: class counts only). No rule changes after.
