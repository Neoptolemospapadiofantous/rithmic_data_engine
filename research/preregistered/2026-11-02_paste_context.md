# 2026-11-02 — "Context filters that improve any setup" on the 25K plan's own legs

Written before any run. The founder pasted a list of generic context filters: trade with the higher-timeframe trend (1h/4h
structure, daily bias); position vs VWAP and its SD bands; sit out the minutes around major economic releases; confluence of
levels (prior-day high + overnight high + round number stronger than one alone); risk in points, size fitted to the stop.
Question: does any of them help the legs that ACTUALLY trade in the 25K plan (config/prop25k_multi_config.json)?

Plan of record: EVALUATION = 10:00 path × direction pair 1R (4 MNQ) + cascade (opening_drive / so_cascade 3R, 4 MNQ) + weak-day
long (hold, 4 MNQ), one position at a time; FUNDED = gap retest 0.75R stop 0.35 ATR (hw_gap_or_retest_rr075_s1 / gor075_s35),
2 MNQ. Baseline (passers.py method, 2020-26 starts, engine eval trades): median first payout 1.6 months, 83 % paid ≤ 3 months,
eval blow-up 61 %, $2,655/yr.

## What already exists (do not repeat)
- HTF trend: cascade only when the 60-min EMA trend agrees FAIL (2026-10-16_vwap_ema); flags' 1h/4h trend at entry FAIL / 15m trend
  at the pole's start PASS on flags only (2026-10-22_context_sizing, _htf_context); 200-day trend regime on gap retest / ORB15 /
  pdm_mom / flag5 FAIL (2026-11-01_regime_filters_live_set, rg_*_trend); course EMA/MACD/RSI on the pair redundant (10-18).
  Never tested: 4h close vs 4h EMA20, 1h close vs 1h EMA20, prior-session direction, 20-session direction on the plan's legs.
- VWAP: pair's VWAP side is inside the rule; VWAP ±1 SD on the pair below the unfiltered rule (2026-10-18_indicator_filters);
  30-min VWAP slope on the live set — none adopted (2026-10-31_vwap_direction_filter, vwd_*). Never tested: inside ±1 SD vs beyond
  +1 SD with the trade on cascade / weak-day / gap retest 0.75R.
- News: cascade CPI/PPI ≈ 0, gap retest FOMC −$9 (news days, 10-1x); 09:50 cascade on 10:00 release days NOT adopted
  (2026-10-17_test_f_news10); so_cascade_nofomc / cascade_noearn scored; gor_event/_noevent (+4.0 vs +9.2, skip = +0.6/trade);
  skipping FOMC/CPI/NFP days FAIL on flags (10-23). Never tested: a ±15-minute window rule on the plan's legs.
- Confluence: sweep confluence (2026-11-02) nothing passes; flag × signal confluence FAIL on the account (10-23). Never tested: a
  level count at the entry of the plan's legs.
- Sizing: conviction / VIX-change sizing ADOPTED on gap retest (lucid), hurts on a $2,000 trail (flex amendment 3); size by room
  to the floor (account tactics) no gain. Stop-fitted sizing never isolated: the account sim already scales every trade to today's
  ATR, i.e. it ASSUMES constant $ risk per trade.

## Variants (35 + 4 references), specs research/ideas/px_*.json, all "symbol": "NQ", "to": "2024-12-31"
References (entries copied unchanged): px_pair (msel_pair: 10:00, straight path ≥ 0.55, momentum or gap side agrees, stop
0.25 ATR, 1R), px_casc (soc_r3: 09:50 > 0.2 ATR, 10:30/11:00/11:30 > 0.35 ATR, stop 0.25 ATR, 3R), px_weak (wdl_fixed: 09:30,
prior IBS ≤ 0.3 and VIX ≥ 20, long, no stop, 15:55), px_gor (gor075_s35: gap side retest of the 15-min range, stop 0.35 ATR,
0.75R). Trade side d = sign(px − open) (pair, cascade), 1 (weak), sign(gap) (gap retest).

Filters, added to the entry condition (a filtered cascade check lets a later check fire, as the rule would live):
| tag | filter |
|---|---|
| h4 | 4-hour trend with the trade: d × (cl(240,1) − ema(240,20)) > 0 (last completed 4h bar, ET-aligned buckets) |
| h1 | 1-hour trend with the trade: d × (cl(60,1) − ema(60,20)) > 0 |
| db | daily bias, prior session up/down with the trade: d × pret > 0 |
| d20 | 20-session direction with the trade: d × r20 > 0 |
| vin | entry inside the VWAP ±1 SD band: abs(px − vwap) ≤ vsd |
| vout | entry beyond +1 SD on the trade side: d × (px − vwap) > vsd |
| nw | no entry within ±15 min of a 10:00 ISM release (first trading day of the month) or of 14:00 on FOMC days (08:30 CPI/NFP/PPI windows end before every leg's first entry) |
| cf1 | ≥ 1 level within 0.1 ATR of the entry among prior-day high/low, overnight high/low, the nearest 100-point round number |
| cf2 | ≥ 2 such levels (the claim: confluence beats one level) |
Cells: pair, cascade, gap retest × all 9 = 27; weak × 8 (no nw: its 09:30 entry is in no window) = 35.

## Pass bar
(1) Readiness v2 R1-R9 no FAIL (research/programs/readiness.cpp on the full-history walk-forward trades, spec copied with "to"
removed) AND R/trade above its reference. (2) The 25K test in its role, passers.py method: eval legs — the leg's engine trades
replaced by the spec's walk-forward trades, reference spec vs filtered spec (earliest-wins merge); a mask check on the engine trades
too (keep an engine trade only on days the filtered spec trades at the same minute). Funded — gap retest reference vs filtered,
2 MNQ. A filter is ADOPTED only if (1) passes AND, against the reference, the median first payout is not later, the ≤ 3-month paid
share is ≥ 2 points higher and net/yr is not lower. Luck bar: 35 cells, a lone pass is a candidate for paper, not a result.

Stop-fitted sizing (account sim only, no spec): (A) the plan as simulated (trades scaled to today's ATR = constant $ risk per
trade); (B) fixed contracts, risk varying with the day's ATR: trades scaled by today's ATR ÷ the trailing 250-session mean ATR
(a high-vol day risks more $); (C) stop-fitted integer contracts: scaled as (B), but each trade sized
floor(U × mean ATR ÷ day ATR), min 1, U = the plan's size (eval 4 / funded 2) — constant $ risk up to integer rounding, as an
executor would do it. Adopt (A)/(C) over (B) only by the same 25K rule.

## Results (2026-11-02; scratch paste_context/: out/ edge_lab reports, score/scorecard.csv, acct.out, sizing.py)
Readiness v2 (R/trade on the walk-forward trades 2011-24, full history; holdout 2025-01 → 2026-10):

| leg | ref | h4 | h1 | db | d20 | vin | vout | nw | cf1 | cf2 |
|---|---|---|---|---|---|---|---|---|---|---|
| pair R/trade | 0.220 READY | 0.206 READY | 0.208 READY | 0.120 NOT | 0.198 READY | −0.095 NOT | **0.252 READY** | 0.218 READY | 0.114 NOT | 0.394 NOT (28 tr) |
| cascade R/trade | 0.207 READY | 0.172 NOT | 0.138 READY | **0.240 READY** | 0.163 NOT | 0.156 NOT | **0.230 READY** | **0.214 READY** | 0.127 NOT | 0.039 NOT |
| weak-day R/trade | 0.189 NOT (R4,R9) | 0.160 NOT | 0.279 NOT (65 tr) | 0 trades | 0.143 NOT | 0.248 NOT | 0.023 NOT | — | 0.138 NOT | −0.174 NOT |
| gap retest R/trade | 0.094 READY | 0.088 READY | 0.081 READY | 0.085 NOT | 0.069 NOT | −0.012 NOT | 0.092 READY (same trades) | 0.093 READY | 0.092 READY | −0.001 NOT |

25K account (passers.py method; ref = baseline 1.6 mo / 83 % ≤ 3 mo / 61 % blow-up / $2,655; leg replaced by its spec, earliest-wins):
- pair: every filter 1.6 mo / 83-85 % / $2,588-2,709 — the pair is the first trade of the day on only ~80 engine eval days, so no
  pair filter moves the account (db and vin reach 85 % but fail readiness).
- cascade (spec ref 1.7 mo / 78 % / $2,527): vout 1.6 / 80 % / $2,579 (meets the rule by the minimum; the mask check on the engine
  trades fails: 1.7 / 83 % / $2,421 vs 1.6 / 83 % / $2,655); db 2.4 / 63 %; nw 1.7 / 78 % / $2,440; h1 1.9 / 73 %; h4 2.8 / 53 %;
  d20 2.5 / 59 %; cf1 2.0 / 71 %; vin 3.1 / 49 %; cf2 3.1 / 49 %.
- weak-day (spec ref 1.7 / 79 % / $2,370): vin 1.7 / 81 % / $2,392 (fails readiness); all others 1.8-2.0 mo, 74-78 %.
- funded gap retest: vout identical; nw 1.6 / 83 % / $2,478; h1 1.8 / 79 %; cf1 2.1 / 63 %; h4 2.3 / 65 %; d20 2.9 / 52 %; db 3.0 / 50 %;
  vin 4.7 / 31 %; cf2 6.0 / 30 %.
Verdict: NO FILTER ADOPTED. Higher-timeframe agreement, daily bias and level confluence lower R on the plan's momentum legs (they
already trade with the day's direction); confluence of 2 levels is worse than 1, not better; the news window costs nothing and gains
nothing (the plan's entries rarely sit in one). Cascade × beyond +1 SD is the only cell that clears both bars on the replace test and
fails the engine-mask check — a paper candidate at most, one of 35 cells.

Stop-fitted sizing (eval 4/4/4, funded gap retest 2): (A) as the sim assumes, constant $ risk: 1.6 mo / 83 % / 61 % / $2,655;
(B) fixed contracts with the day's ATR varying around its 250-session mean: 2.0 mo / 70 % / 64 % / $1,678; (C) floor-integer
stop-fitted: 2.2 mo / 66 % / 61 % / $1,705 (floor undersizes — mean < 4 units); not pre-registered: (C) rounded to nearest,
mean 4.0 units: 1.8 mo / 78 % / 60 % / $2,635. Constant-risk sizing is worth ~13 points of ≤ 3-month payouts over fixed contracts —
and the 1.6-month baseline ALREADY assumes it, while the multi executor trades fixed multi_qty_* contracts (case B). Adopt: size
each entry to a fixed $ risk from the day's ATR, rounded to the nearest contract (not floor), or quote the plan at B's numbers.
