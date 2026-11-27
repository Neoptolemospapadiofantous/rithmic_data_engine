# 2026-11-03 — pasted hypotheses 91-100 (regime / day-type filters) + an earnings-impulse proxy

Founder: "add to do and test these as well" (docs/plan_2026-11-03.md §C/§D). Lane 5 of 5. Written BEFORE any run. Read-only:
NQ/ES 1m cache (`data/edge_lab/cache/*.csv`, ET wall-clock epochs, ends 2026-10-16), VIX (`data/regime/VIX_History.csv`), FRED
10-year (`macro.csv`), BLS/FOMC calendars (`releases.csv`, `fomc.txt`), big-tech earnings sessions (`events.csv`).

## The paste's instruction and how it is read
"Run every item with and without the filters in 91-99, since the filter is often the edge" → each filter is applied to the project's
SURVIVING legs only, on their frozen walk-forward trades (`data/readiness/all/reports/<id>__full.wf_trades.csv`, edge_lab, full history,
same entries): `so_cascade` (2,322), `gap_or_retest` (1,352), funded `hw_gap_or_retest_rr075_s1` (1,005), `pdm_gap` (495),
`pdm_mom` (362), `weak_day_long` (824). A filter is a take/skip on those exact trades — it never changes entries or exits.

## Triage
| # | hypothesis | status | prior evidence (do not re-derive) |
|---|---|---|---|
| 91 | trend vs range day by first-hour range ÷ 20-day ADR | TESTABLE NOW as a filter (the classifier half is ALREADY TESTED) | testA_switch 2026-11-02: 09:45 trend classifier AUC 0.517 (fails), range-size classifier works (R² 0.20) but loud ≠ trend; cascade rvol ≥ 1.2 FAIL (16-10b); effort-vs-result NOT ADOPTED (18-11); range-day fades FAIL (18-39); quiet-morning MR NO (11-02) |
| 92 | VIX buckets <15 / 15-20 / 20-30 / >30 per strategy | ALREADY TESTED (re-tabulated here as description) | gap rule VIX buckets: no rule (18-19); cascade VIX<20 2-unit FAIL (16-02e); condition matrix (16-13b); weak-day VIX grid (16-09b); VIX fell ≥3 % = the one regime that works (2026-11-01_regime_filters_live_set, adopted as SIZING); vixc5 / VIX-like signals (2026-11-01_vix_like_signals); VIX-fell short size rule (18-09) |
| 93 | yesterday's realised vol ÷ VIX (implied rich → mean reversion) | TESTABLE NOW — new | nothing tested on rv/iv; nearest: realised skew S-RSK NOT READY (mass_academic), term structure vts FAIL (16-15) |
| 94 | gap up/down × open inside/outside prior range | PARTLY TESTED; the inside/outside cut is TESTABLE NOW | gap side is IN the gap legs by construction; cascade_gap_agree PASS (as its own idea); weak_day_gapdown/gapup; cascade_on_break; 19-02c gap fills |
| 95 | dealer gamma from QQQ/NDX OI | NEEDS DATA | free OI by strike not available (2026-11-01_gamma_exposure: philippdubach dataset 404; CBOE/ORATS/Theta/Databento paid); proxies already failed: SqueezeMetrics SPX GEX ≤ 33 on gap retest +0.138 vs +0.079 R, p 0.057 (testB_freedata); RSI-5 < 50 proxy reverses in 2025-26 (scholar_round S3) |
| 96 | 0DTE share of option volume → afternoon range | NEEDS DATA | needs option volume by expiry; the May-2022 daily-expiry break was tested: no 0DTE step, the GAP family is what weakens (2026-11-03_0dte_split) |
| 97 | skip when ES has not confirmed within 5 min | MOSTLY TESTED; the 5-minute cut is TESTABLE NOW | cascade_es_agree FAIL (16-10a); gap rule: ES agrees on 94 % of days, no rule (18-19); ES confirmation = size rule on cascade (18-09); ES is a feature of every meta model |
| 98 | intraday 10-year futures correlation | NEEDS DATA (intraday); daily proxy ALREADY TESTED, re-run on all legs here | cascade after ≥7 bp y10 move FAIL (16-05b); weak-day y10 fell NOT ADOPTED (16-05c); bond_shock_day FAIL (11-01); vx 10-year change FAIL (vix_like_signals). No ZN/TY bars on the box (bot/data/raw has NQ/ES only) |
| 99 | exclude tier-1 release days | ALREADY TESTED (re-run uniformly here) | news days ADOPTED narrowly: cascade CPI/PPI ≈ $0, gap retest FOMC stand-aside (18-36b, gap_or_retest__nofomc); gap rule BETTER on news days (18-33c); 10:00 releases watch item (17-26); news window nw (paste_context): no gain |
| 100 | 6m IS / 2m OOS, keep if ≥ 70 % of OOS windows positive | METHOD — compared with edge_lab's walk-forward gate | edge_lab: monthly re-pick on the prior 12 months, gate = pooled OOS ≥ 30 trades, net > 0, PF ≥ 1.05 (+ controls) |

## Filters tested (fixed now; every threshold is look-ahead free)
Days: RTH 09:30-16:00 ET. ADR20 = mean of the prior 20 RTH high-low ranges. "Trailing median / tercile" = over the prior 252 sessions.
- **F91 wide opening** (trend-day read): R30 = (09:30-09:59 high − low) ÷ ADR20 > its trailing median → keep. Applies to trades entering
  ≥ 10:00 (pair, gap-retest entries after 10:00, cascade re-checks). Earlier entries are not classified (reported as n/a). F91b: the
  paste's literal first HOUR (09:30-10:29) for entries ≥ 10:30. Hypothesis direction: the momentum legs do better on wide openings.
- **F92 VIX bucket** of the prior VIX close: <15 / 15-20 / 20-30 / ≥30. Rule: a bucket is skipped only if negative in BOTH 2011-18 and
  2019-24 for that leg.
- **F93 rv/iv**: rv = yesterday's RTH 5-minute log-return st. dev. × √(78·252) × 100; iv = yesterday's VIX close; rich = rv/iv below its
  trailing 33rd percentile. Momentum legs keep NOT rich; weak_day_long (mean reversion) keeps RICH.
- **F94 open outside the prior RTH range** (open > prior high or < prior low) → keep; the 4-way gap class (up/down × inside/outside)
  is reported.
- **F97 ES confirms within 5 minutes**: ES close of the minute before entry minus ES close 5 minutes earlier has the trade's sign → keep.
- **F98d rates shock (daily proxy)**: |y10c| ≥ 7 bp (last daily 10-year change known before the day) → skip.
- **F99 tier-1 day**: CPI, NFP, FOMC days → skip (F99b adds PPI).

## Pass rule per filter × leg (fixed now)
Metric: points per trade at today's size (gross × 307 ÷ the trade's ATR) minus 1.5 pt live cost; edge_lab's raw net (1.0 pt) is reported
too. Fit 2011-24, eras 2011-18 / 2019-24, holdout 2025-01 → 2026-10. A filter is ADOPTABLE on a leg only if ALL hold:
(a) 2011-24 kept > base > complement; (b) beats a random skip of the same count per year in ≥ 99 % of 2,000 draws (≈ 45 cells → 95 %
would admit ~2 by luck; 95-99 % is recorded as "candidate"); (c) kept − complement > 0 in both eras; (d) holdout kept − complement > 0;
(e) kept keeps ≥ 30 % of trades; (f) kept positive at 1.5 pt. Anything that passes goes to edge_lab + readiness, never to live.

Formal edge_lab cross-check (full gates, sealed `to` 2024-12-31) for the two new spec-expressible filters on the two biggest legs:
`h100_91_*` (F91 as `t >= 600 && rhi(30) - rlo(30) > w*atr` vs `<= w*atr`, so both sides hold only entries ≥ 10:00; w = 0.41, the
full-sample median of R30 ÷ ATR14 computed from prices only — amended before the run: the first draft let pre-10:00 entries through on
the wide side only, which made the pair non-comparable) and
`h100_94_*` (F94 as `open > ph || open < pl`), each with its complement, on so_cascade and gap_or_retest.

## F100 method check
For each leg, cut the walk-forward OOS trades into fixed 2-month blocks (Jan-Feb, …); share of blocks with trades that net > 0, 2011-24
and 2019-26. State which current legs the 70 % rule would remove. (The legs are 1-variant or few-variant, so a 6-month re-pick changes
little; the block share is the binding part of the rule.)

## Earnings proxy (free, owned data only)
`events.csv` = 343 reaction sessions of NVDA, AAPL, MSFT, AMZN, GOOGL, META, AVGO 8-K item 2.02 filings 2010-07 → 2026-03 (built
2026-10-16 in a scratch step; dates only — no company, time, or weight in the file). ON = NQ price at 09:25 (close of the 09:24 bar) −
prior RTH close (15:59 bar). Tests on earn sessions vs all other sessions:
- E1 continuation: sign(ON) × (15:55 − 09:30) at today's size; E2 same for 09:30 → 10:00; E3 both only when |ON| ≥ 0.25 ATR.
- Earn minus other, permutation p (5,000 label shuffles within year), 2011-24; holdout 2025-26 sign.
PASS (→ worth paying for a fuller build) only if earn − other > 0 at p ≤ 0.05 in 2011-24, same sign in 2025-26, and the earn-day signed
mean > 1.5 pt. Prior tests to cite: cascade_earn FAIL (t 1.2), m3_earn_gap FAIL walk-forward, 8-K gap continuation 52.3 % vs 51.0 %
(testB_freedata), earnings size-up NOT ADOPTED (19-05b).

Program: `research/programs/h100_filters.py` → `research/programs/out/h100_filters.txt`.

## Result (appended after the runs, 2026-11-03 ~13:30 ET)
Outputs: `research/programs/out/h100_filters.txt` (Python, deterministic seed), `data/edge_lab/reports/h100_{91,92,94,ef}_*.md`.
Points per trade at today's size − 1.5 pt (2011-24) unless marked. ~48 filter × leg cells → at the 95 % random-skip level ~2 pass by luck.

**No filter is adoptable (0 cells reach the 99 % bar). Three "candidates" (95-99 %, both eras and holdout same sign), forward record only:**
| filter × leg | kept | complement | rand-skip | k−c 11-18 / 19-24 / hold | note |
|---|---|---|---|---|---|
| F92 weak_day_long skip VIX 15-20 | +27.0 (545) | −13.2 (216) | 98.2 % | +42.5 / +38.6 / +111 (49 kept) | edge_lab: skip1520 PASS (+10.15 raw, t 2.32); only1520 FAIL screen −11.24, dir control 9.5 % (reliably loses). Non-monotonic (<15 positive, 15-20 negative, ≥20 positive) — the classic shape of noise; the known lever is VIX ≥ 20 |
| F93 pdm_gap keep rv/iv NOT rich | +28.6 (299) | +4.7 (145) | 98.2 % | +19.9 / +28.6 / +29.4 (36) | raw@1.0 +15.7 / +3.2; the gap side is the leg fading in 2025-26 (base −1.3); new variable, needs readiness |
| F97 so_cascade ES 5-min confirms | +14.6 (1,356) | +5.0 (757) | 95.4 % | +4.5 / +14.8 / +20.8 (149) | raw@1.0 complement +0.77 ≈ cost; cascade_es_agree (ES since open) FAILED 2026-10-16 — only the 5-minute window shows it; ES not in the spec language → meta / readiness route |

Every other cell fails, most by sign flips between eras or in the holdout. Highlights: F91 wide opening helps pdm_mom (+23.0 vs +1.5, 96 %)
but holdout −39; F94 open outside range helps so_cascade (+17.5 vs +6.7, 97.5 %) but holdout −28.6; F99 tier-1 skip HURTS every momentum
leg (news days are the pair's best days: pdm_gap complement +52.9, rand-skip 0.9 % — confirms 18-33c; the FOMC stand-aside on the gap
retest is not re-supported: complement +26.9 on all tier-1 days); F93 rich-IV mean reversion for weak_day_long is the WRONG sign (−11.3 vs
+24.7); F98d |y10c| ≥ 7 bp skip: nothing (sign flips); F97 on the gap legs: ES agrees 93-94 % of trades (redundant, as in 18-19).

edge_lab cross-check (full gates, sealed 2024-12): BOTH sides of every split PASS — the filter re-cuts a passing leg, it does not make
one. h100_91_casc wide +5.46 (1,123, t 3.05) / narrow +4.75 (725, t 2.22); h100_91_gor wide +8.69 (415) / narrow +6.74 (557);
h100_94_casc out +6.05 (809) / in +3.77 (1,257); h100_94_gor out +8.40 (555) / in +9.81 (596). Raw edge_lab points.

**F92 VIX buckets** (table in the out file): no bucket is negative in both eras on any momentum leg; only weak_day 15-20 (above).

**F100**: share of 2-month OOS blocks net > 0, 2011-24 / 2019-26: so_cascade 69.7 / 80.0 %, gap_or_retest 67.6 / 77.3, funded rr075
67.3 / 68.2, pdm_gap 55.0 / 64.4, pdm_mom 54.5 / 65.1, weak_day_long 60.0 / 62.5. The ≥ 70 % rule would DROP all six surviving legs on
2011-24 (the two biggest pass it on 2019-26). It measures trades per window × win rate, not edge: a 2R leg at ~40 % wins and 4-6 trades a
window cannot reach 70 % even with a real edge (pdm_mom t 3.85, PF 1.74). Not adopted; edge_lab's pooled OOS + controls stays the gate.
It does say what the account sims already say: the pair is lumpy — half of 2-month windows lose.

**Earnings proxy: FAIL.** 332 earn sessions (7 megacaps, dates only). Overnight move on earn days is larger (median 0.41 vs 0.28 ATR) but
does not carry: E1 with the overnight move 09:30→15:55 +6.05 vs −0.53 (p 0.30), holdout −87.6 (26); with |ON| ≥ 0.25 ATR +0.55 (p 0.42).
The first 30 minutes REVERSE it (E2 −14.2 vs −3.7, i.e. a fade looked +11 at today's size, holdout also reversed) — post-hoc, so it went
straight to edge_lab as `h100_ef_earn_fade30`: FAIL at CONTROLS (+1.37 raw pts on 203, t 0.46, dir 79.5 %, day 61 %); its non-earnings
twin FAIL walk-forward (+0.02). Consistent with cascade_earn, m3_earn_gap and testB_freedata. Not worth paying for data on this route.
