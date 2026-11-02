# 2026-11-02 — Momentum family: raise the edge PER UNIT OF RISK by SELECTION (trade fewer, better days)

Written before any run. Goal (founder): get a Select Daily 25K ($1,500 target, $1,000 EOD trail, $600 DLL) paid as fast as
possible, NQ only. The plan of record (eval pair 4 + cascade 4 + weak-day 4 MNQ, funded pair 2) pays a first payout in a median
2.1 months, 64 % within 3 months, blow-up 61 % per evaluation, $2,408/yr net (passers.py method, 2020-26 starts). The edges are
~0.1-0.2 R/trade, so an evaluation is close to a zero-edge random walk at any size. Hypothesis: the SAME entries taken only on
pre-identifiable better days carry more R per trade, and fewer, richer trades move the account faster than many thin ones.

No new signals. Every entry, stop, target and parameter grid is copied unchanged from an existing spec; only a day/context
filter is added. Specs research/ideas/msel_*.json, all cut at 2024-12-31 ("to") so 2025-01 → 2026-10 is a sealed holdout.

## Bases (entries unchanged)
- PAIR — the 10:00 path × direction pair at 1R (pdm_mom_hw ∪ pdm_gap_hw, T 600, straight path b 2, s 1, rr 1, stop 0.25 ATR):
  at 10:00 the move from the open is straight (|px−open|/day range ≥ 0.55) and the 45-min momentum side OR the gap side agrees
  with it; trade sign(px−open). Run from 2010 (pdm specs started 2019; the map was chosen on 2010-18, so those years are seen).
- PM — the momentum leg alone (pdm_mom_hw, rr 1).
- SC — so_cascade (its own 54-variant grid).  GOR — gap_or_retest (stopk 0.25/0.35, 2R).  SO — strong_open.  M3 — mom_scan_3_pb.

## Filters (known at the entry)
- L  forecast-LOUD day: prng × (onh − onl) ≥ 0.72 × atr² (prior RTH range × overnight range, both in ATR; cut = the 2/3
  quantile of 2011-18, fixed). A fixed-weight proxy of the 2026-11-02 audit's walk-forward ridge range forecast (89 % agreement
  with its loud tercile; loud days realise 1.21 vs 0.93 ATR). Q = its complement (control).
- V  VIX fell ≥ 3 % yesterday (vixc1 ≤ −0.03).
- C  conviction score ≥ 3 (daily25_sim score(): 1 + overnight 18:00→09:30 move with the trade + 09:50 close in the trade-side
  quarter of the 09:30-09:50 range + |09:50 − open| ≥ 0.35 × that range).
- A2 both pair legs agree (momentum side AND gap side = the trade side); A3 = A2 AND the cascade's 09:50 check fired that side
  (|09:50 − open| > 0.25 ATR); G (cascade) = gap agrees with the open move (= cascade_gap_agree, v1-tested, never scored on v2 or
  the 25K).
- First trade of the day only is already the account sim's rule (one position a day, adopted 2026-11-01) — not a variant.
- Take/skip model: not re-run — it failed the meta gates on every leg but the gap retest (2026-11-01_takeskip_all_legs).

## Variants (28 cells; ≤ 40)
PAIR: base, L, Q, V, C, A2, A3, L∧C, L∧A2 (9) · PM: base, L, C, L∧C (4) · SC: L, Q, V, C, G, L∧G, L∧C (7) ·
GOR: L, Q, C, V, L∧C (5) · SO: L, C (2) · M3: L (1). Bases SC, GOR, SO, M3 are already scored (data/readiness/scorecard.csv).

## Pass bar
Readiness standard v2, R1-R9 (docs/readiness_standard.md): research-ready = no FAIL in R1-R9. scored with
research/programs/readiness.cpp on the full-history walk-forward trades (spec copied with "to" removed, as scripts/readiness.sh).
A filter is a SELECTION GAIN only if its R/trade beats its base's AND (for L) beats its complement Q.

## The real test — the 25K account (passers.py method: load_wf/run/chain1/rep/merge, 2020-26 starts, 252 sessions)
For every research-ready (or one-WARN-short) variant: (a) replacing the pair in the plan's eval and funded legs, (b) added to the
plan's evaluation on days it does not trade (2 and 4 MNQ), (c) alone at 3/4/6 MNQ (funded = half, min 1… reported as eval/funded).
Report median first payout, % paid ≤ 2 / ≤ 3 months, blow-up per evaluation, net/yr. It BEATS the plan only if the median first
payout is below 2.1 months AND ≤ 3-month paid share ≥ 64 % (blow-up and net/yr reported alongside). The 25K window overlaps the
holdout; its trades are walk-forward, but a pick made here is a candidate for paper, not a result.

## Results (2026-11-02; scratch msel/: out/ edge_lab reports, score/scorecard.csv, acct*.py account sims)
Readiness v2 (R = today-cost net / stop; t on ATR-scaled trades; holdout 2025-01 → 2026-10):

| variant | wf n | R/trade | PF | t | holdout n / PF | level |
|---|---|---|---|---|---|---|
| PAIR base (from 2010) | 669 | 0.220 | 1.58 | 5.93 | 83 / 1.46 | RESEARCH-READY |
| PAIR × C (score ≥ 3) | 599 | 0.233 | 1.63 | 5.99 | 73 / 1.57 | RESEARCH-READY |
| PAIR × A2 (both legs) | 161 | 0.302 | 1.91 | 4.14 | 20 / 2.00 | RESEARCH-READY (R8 WARN, n < 30) |
| PAIR × A3 | 121 | 0.369 | 2.22 | 4.48 | 13 / 1.33 | NOT (R2 n < 150) |
| PAIR × L / × Q | 220 / 413 | 0.229 / 0.178 | 1.61 / 1.45 | 3.54 / 3.75 | | NOT (R4) / READY |
| PAIR × V | 161 | 0.130 | 1.31 | 1.71 | | NOT (R4, R9) |
| PM base / × C / × L | 405 / 355 / 127 | 0.217 / 0.217 / 0.309 | 1.57 / 1.57 / 1.92 | 4.55 / 4.27 / 3.72 | | READY / READY / NOT (R2) |
| SC × C / × G / × V | 1397 / 813 / 628 | 0.210 / 0.314 / 0.200 | 1.38 / 1.59 / 1.39 | 5.16 / 5.72 / 3.52 | 139 / 1.22 · 84 / 0.86 · 63 / 1.07 | READY (G, V: R3 WARN) |
| SC × L / × Q | 807 / 1303 | 0.142 / 0.107 | | 2.62 / 2.33 | | NOT (L: R3 FAIL; Q: R9) |
| GOR × C | 697 | 0.288 | 1.67 | 6.06 | 70 / 1.15 | RESEARCH-READY |
| GOR × V | 420 | 0.259 | 1.70 | 4.75 | 41 / 1.35 | RESEARCH-READY |
| GOR × L / × Q / × L∧C | 487 / 667 / 249 | 0.113 / 0.206 / 0.243 | | 2.07 / 4.57 / 3.00 | | NOT / READY / READY (2 WARN) |
| SO × C / × L | 920 / 398 | 0.192 / 0.189 | 1.37 / 1.38 | 4.10 / 2.76 | | READY / NOT (R3, R6) |
| M3 × L | 660 | 0.123 | 1.24 | 2.51 | | NOT (R3, R4) |
| PAIR × L∧C / L∧A2, PM × L∧C, SC × L∧C / L∧G | | | | | | NOT |

Bases for reference (scorecard.csv): so_cascade 0.159 R, gap_or_retest 0.167, strong_open 0.148, mom_scan_3_pb 0.094.

Findings: (1) the 09:30 range forecast does NOT select better momentum trades — forecast-loud days are WORSE per R on the cascade,
gap retest, strong open and mom_scan (all fail controls) and equal on the pair; the 2026-10-19 finding stands (range is
forecastable, R per trade does not depend on it). (2) Conviction score ≥ 3 is the one selection that lifts R across bases where
the score has room: gap retest 0.17 → 0.29 (t 6.1), cascade 0.16 → 0.21, strong open 0.15 → 0.19; on the 10:00 pair it barely
moves (0.22 → 0.23) because the straight-path entry already contains the score's content. (3) VIX-fall helps the gap retest
(0.26 R) and the cascade (0.20) but HURTS the 10:00 pair (0.13, fails R4). (4) Leg agreement (A2/A3) raises R to 0.30-0.37 but
leaves 10-15 trades/yr.

25K account (passers.py method, 2020-26 starts): NOTHING BEATS THE PLAN (2.1 mo median, 64 % ≤ 3 mo, 61 % blow-up, $2,408/yr).
Best alternatives: pair × C replacing the pair 2.5 mo / 58 % / 62 % / $2,038; cascade replaced by so_cascade × C or strong_open ×
C in the eval 2.3 mo / 62 % / 65 % resp. 60 % / ~$2,100; funded pair 2 + gor × V 2 → slower (3.2 mo, 47 %) but $2,880/yr. Alone
at 3/4/6 MNQ every variant is ≥ 4.4 months. Adding a variant to the plan's evaluation changes nothing: the plan already trades
almost every momentum day (one position a day; pair variants add 0-1 new days, gap-retest variants 57-127). The bottleneck is
frequency in the FUNDED leg, not R per trade: a payout cycle needs ≥ 5 traded days with no dominant day, and every selection
cuts the trade count faster than it raises R. Selection is a quality lever for a larger / capital account, not a speed lever for
the 25K.
