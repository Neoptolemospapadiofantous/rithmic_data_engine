# Test A2 (2026-11-02): Bitcoin lead, pre-open order book, Europe's close as a funded leg

Founder approved "A". NQ is the only traded instrument. Written BEFORE any of the runs below. 20 variants in total
(cap 30). Scratch: `/tmp/claude-1000/…/scratchpad/testA2b/` (not part of the repo).

## Overlap with earlier tests (research/README.md)
- `btc_weekend_monday` (2026-10-16): Mondays, BTC return Fri 16:00 → 09:30, |r| > 2/4 % → NQ 09:30–15:55. FAIL controls.
- `nf_xm_btc_catchup` (2026-10-28): BTC moved, NQ gap small → NQ catches up. FAIL walk-forward.
- BTC arsenal (2026-11-01): NQ strategies traded ON BTC — not BTC as an NQ signal.
- Cross-market Europe/Asia (2026-11-01): `eu_close_cont` edge_lab PASS; never tested as a funded leg.
New here: BTC's overnight move on EVERY day (not just Monday, not just small-gap days), its 30-minute horizon, and BTC
as a confirm/veto of the live legs; the pre-open (09:25–09:29:59) MBO book; eu_close_cont on the 25K funded account.

## 1. Bitcoin lead (9 variants)
Signal `xr` = BTCUSDT return from NQ's prior RTH close (16:00) to the last BTC minute before 09:30 (edge_lab `xr`,
`pair: BTCUSDT`; weekends included in Monday's value). Data 2020-01 → 2026-10.
- Description (not a variant): Pearson / Spearman correlation and sign hit-rate (|z| > 1, z = xr / its trailing 60-day
  std) of xr vs NQ gap/ATR, 09:30→10:00 move/ATR, 09:30→15:55 move/ATR; each against 2,000 shuffled-label draws; the
  30-min and day horizons also with the gap partialled out (BTC adding information beyond NQ's own overnight move).
- Standalone trades, edge_lab specs, `to` 2024-12-31, from 2020-01-06:
  - `tb_btc_on_day`: at 09:30, abs(xr) ≥ z → sign(xr), stop stopk·ATR, flat 15:55; z ∈ {0.01, 0.02}, stopk ∈ {0.25, 0.5} (4)
  - `tb_btc_on_30m`: same entry, stop 0.25 ATR, flat 10:00; z ∈ {0.01, 0.02} (2)
  Pass = readiness v2 R1–R9 (docs/readiness_standard.md). Stated in advance: R4 needs 2011-15 and BTC data start in
  2020, so R4 cannot pass — the best reachable level is NOT READY unless the scorer skips missing eras; reported as is.
- Filters (3): agree = sign(xr) = trade direction and |xr| ≥ 0.5 %; disagree = opposite and |xr| ≥ 0.5 %; neutral kept.
  Bases: the 10:00 pair (engine path_dir trades 2020-26), the cascade (`so_cascade` wf trades), the gap retest
  (`gap_or_retest` wf trades). Pass = kept R/trade > all-trades R/trade AND agree − disagree R/trade beats 95 % of
  2,000 shuffled-label draws AND the 25K model (eval 4/4/4, funded gor075 2) improves: lower median months to first
  payout or higher ≤3-month share, with net/yr not lower.

## 2. Pre-open order book (7 variants) — MBO NQ.c.0 2023-03 → 2026-03 only (~3 years: low power, said in advance)
Features over 09:25:00.000–09:29:59.999 ET, rebuilt from MBO: F1 time-weighted top-of-book imbalance
(bq−aq)/(bq+aq) sampled every 100 ms; F2 aggressor net volume (buy − sell)/(buy + sell); F3 top-of-book order-flow
imbalance (Cont–Kukanov–Stoikov) / mean top depth. Control F0 = pre-open price change 09:25 → 09:29:59.9 / ATR.
- Description: corr and sign hit-rate vs the 09:30→10:00 move / ATR, shuffled labels, partial on F0 and gap.
- Standalone (3): at the 09:30 open go sign(F), F ∈ {F1, F2, F3}, when |F| ≥ its trailing 60-day std; stop 0.25 ATR,
  flat 10:00 (exit at the 09:59 close), cost as passers.py at a 10:00-like fast entry (0.91 + 0.45 + 0.010·ATR, +0.5 on
  a stop), points at today's ATR 307. Discovery 2023-03 → 2024-12, confirmation 2025-01 → 2026-03. v2 R2/R4/R6 cannot be
  computed (no 2011-24 book) → NOT READY by construction; it can only be a CANDIDATE if discovery net > 0 with t ≥ 3,
  confirmation net > 0, and it beats 99 % of shuffled-direction draws.
- Filters (4): F2 and F3 agree vs disagree on the 10:00 pair and on the gap retest (same pass rule as section 1).

## 3. Europe's close as a funded leg (4 variants)
Read eu_close_cont's and eu_close_cont_vf's v2 verdict from data/readiness/all/scorecard.csv. 25K model: eval 4/4/4
(engine trades), funded gor075 2 MNQ PLUS eu_close_cont (or _vf) at 1 or 2 MNQ; one trade a day, earliest wins
(causal: at 11:30 the leg trades only if the gap retest has not traded yet). Baseline 1.6 mo / 83 % ≤3 mo / $2,655.
Pass = lower median months or higher ≤3-mo share, with net/yr not lower.

## Results (appended after the runs — tests unchanged)
Scripts and outputs in scratch `testA2b/` (daily.py, btc_desc.py, filt.py, mbo/preopen.cpp, mbo_an.py, eu.py). Points at
today's ATR 307 after today's cost; R = net / stop.

### 1. Bitcoin — NO
- Predictive (1,423 days 2020-04 → 2026-10): BTC overnight z vs NQ GAP r +0.36, |z|>1 sign hit 77 % (shuffled p 0.000) —
  but that is the same overnight move seen in two markets, not tradable. vs 09:30→10:00: r −0.02, hit 46 % (p 0.93);
  vs 09:30→15:55: r −0.02, hit 51 % (p 0.45); with the gap partialled out r ≈ 0. Same in 2020-24, 2025-26 and Mondays.
- `tb_btc_on_day`: FAIL at CONTROLS (sealed WF 418 trades, +9.8 pts net, PF 1.19, t 1.48; random direction 90 %;
  2022 = all of it, 2023 −652 pts). v2: NOT READY (R2, R3, R4, R6, R7, R9 FAIL; R8 WARN holdout 44 trades −0.19 R).
- `tb_btc_on_30m`: FAIL at SCREEN (181 trades, −5.7 pts, PF 0.77). v2 NOT READY.
- Filters (agree vs disagree, |xr| ≥ 0.5 %): 10:00 pair 77 trades, diff −0.22 R (p 0.81); cascade +0.02 R (p 0.40);
  gap retest −0.29 R (p 0.998 — the OPPOSITE: BTC against the gap +0.40 R vs with it +0.11 R, both eras; seen, not
  planned → a hypothesis only). 25K: every veto placement is slower (funded veto 2.2 mo / 66 % ≤3 mo / $1,817).

### 2. Pre-open book — NO (power: 733 days)
- F0/F1/F2/F3 vs 09:30→10:00: r −0.02 / −0.01 / +0.04 / −0.06, sign hits 50.1–52.3 %, none beats shuffled at 95 % on
  the planned sign (F2 partial r +0.07, p 0.03 — 2025-26 only, discovery −0.003).
- Standalone (|z| ≥ 1, ~73/yr): F1 +1.2 pts PF 1.04 t 0.2 (discovery +6.5, confirm −5.9; random dir 56 %); F2 +5.9 PF 1.19
  t 1.1 (discovery −1.7 → fails); F3 −12.7 PF 0.67 t −2.6 both halves (the fade is seen, not planned). No candidate.
- Filters: F2 agree vs disagree on the gap retest +0.30 vs +0.01 R (p 0.022, both halves), on the pair +0.42 vs −0.16 R
  on 44 trades (p 0.013, discovery diff only +0.10); F3 p 0.10–0.23. With 7 tests none clears p < 0.007. 25K (starts
  inside the MBO window): baseline 1.5 mo / 85 % / $3,457; F2 veto on the funded gap retest 1.8 / 80 % / $3,407 (worse);
  F2 veto on the eval pair 1.5 / 90 % / $3,745 — but the failed F3 veto gives the same 90 % (the engine pair is ≈ 0 R at
  today's cost, so dropping any pair trades helps): not filter-specific. FAIL.

### 3. Europe's close as a funded leg — NO
- v2: eu_close_cont NOT READY (R2 FAIL WF exp +0.058 R, R9 FAIL t 2.29; holdout 140 trades PF 1.54); eu_close_cont_vf
  RESEARCH-READY (R8 WARN 25 holdout trades, R9 WARN t 2.77).
- 25K, causal earliest-wins: baseline 1.6 mo / 83 % / $2,655; + eu_close_cont 1 MNQ 1.7 / 81 % / $3,015; 2 MNQ 2.2 / 66 % /
  $2,278; + _vf 1 MNQ 1.6 / 82 % / $2,332; 2 MNQ 1.9 / 73 % / $1,953. More money at 1 MNQ, never faster → FAIL by the rule.
