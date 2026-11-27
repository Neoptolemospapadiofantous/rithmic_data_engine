# 2026-11-02 — Mass web search, lane ACADEMIC (prefix m1_): peer-reviewed intraday index-futures predictability

Written BEFORE any run. Brief: scratchpad mass/BRIEF.md (founder: first Tradeify Growth 25K payout ASAP; wanted = intraday NQ
setups outside the known family — opening move / 10:00 momentum / path×direction / gap retest / weak-day long / cascade).
Every candidate was checked against research/README.md and research/ideas/; the ones already tested are listed and NOT re-run.
Pass = readiness standard v2 R1-R9 (docs/readiness_standard.md) = RESEARCH-READY. edge_lab specs are cut at 2024-12-31
(2025-01 → 2026-10 holdout sealed). NQ, confirm ES. Order-flow spec (m1_ofi_30) uses the only aggressor-side data we own,
2023-03 → 2024-12 in-sample.

## Candidates (source → rule → in ledger?)

| # | source | hypothesis | in ledger? → test |
|---|---|---|---|
| 1 | Xiao, Yin & Zhao, "Jumps, news, and subsequent return dynamics: an intraday study", J. Financial Research 43(3) 2020, 705-731, doi 10.1111/jfir.12223 (https://econpapers.repec.org/RePEc:bla:jfnres:v:43:y:2020:i:3:p:705-731) — S&P 500 E-mini incl. | NO-NEWS intraday jumps (return ≫ local volatility) are followed by reversals for ≥ 60 min; negative jumps reverse more | PARTLY (vol_range_bias.cpp: big 1m bars by VOLUME + range vs the clock minute, NO BIAS). New here: return-based jump vs the last 30 minutes' own true range (Lee-Mykland style, no volume condition), non-release days only, 60-min fade, negative-only variant → `m1_jump_rev` |
| 2 | same paper | SCHEDULED-news jumps (08:30 releases) are followed by reversals | PARTLY (news-day tests follow/fade the RTH open; the 08:31 → 09:31 fade of the release bar itself is new) → `m1_jump_news08` |
| 3 | Campbell, Grossman & Wang, QJE 1993; Llorente, Michaely, Saar & Wang, JFE 2002 (https://typeset.io/pdf/trading-volume-and-cross-autocorrelations-in-stock-returns-4yivtfrgwu.pdf context) | price moves on LOW volume (liquidity-driven) reverse; moves on HIGH volume (informed) continue — applied to 30-min bars, volume vs the same slot's 20-day norm | NO (no volume-conditioned 30-min autocorrelation in the ledger; the 1-5 min tape filter and HKS same-slot periodicity are different) → `m1_cgw_vol` |
| 4 | Nagel, "Evaporating liquidity", RFS 25(7) 2012 (https://www.nber.org/papers/w17653) | returns to liquidity provision (short-term reversal) rise steeply with the VIX | PARTLY (reversal set: fade the 15:30 / lunch move, unconditional — FAIL). New: fade a large 30-min move ONLY when VIX ≥ 20 / 25 → `m1_nagel_vix` |
| 5 | Chordia & Subrahmanyam, "Order imbalance and individual stock returns", JFE 2004 (https://www.cis.upenn.edu/~mkearns/finread/Chordia_buy-sell_orders.pdf); Hendershott & Menkveld, "Price pressures", JFE 2014 (inventory-driven transitory pressure) | imbalances are autocorrelated → the last 30-min aggressor imbalance predicts the next 30 min (follow); vs inventory price pressure reverses (fade) | PARTLY (order flow tested at 10:00, as bursts ≥ 5/day, on big 1m bars, as a cascade filter — never the 30-min imbalance → next 30 min, both signs) → `m1_ofi_30` (2023-03+ only) |
| 6 | Amaya, Christoffersen, Jacobs & Vasquez, "Does realized skewness predict the cross-section of equity returns?", JFE 118 2015 (via Koike & Liu, AISM 2019 https://www.ism.ac.jp/editsec/aism/71/0703.pdf) | negative realized skewness of intraday (5-min) returns → higher next-period return | NO (only the CBOE SKEW index was tested) → scratch `S-RSK` |
| 7 | Patton & Sheppard, REStat 97(2) 2015 (signed jumps, https://econpapers.repec.org/RePEc:tpr:restat:v:97:y:2015:i:2:p:683-697); Bollerslev, Li & Zhao 2014 draft "Good volatility, bad volatility and the expected stock returns" | signed jump variation (up minus down realized semivariance) predicts returns with the sign of the up side | NO → scratch `S-SJV` (yesterday → today, and the morning → the afternoon) |

Skipped as already in the ledger (not re-run): Gao-Han-Li-Zhou first → last half hour, its jump-magnitude version and Rosa
JFM 2022 overnight → last half hour (StarNet Gao FAIL, wi_on_lasthalf FAIL; first-30-min direction = the known 10:00 family);
Baltussen et al. JFE 2021 gamma / last half hour (FAIL); Heston-Korajczyk-Sadka / Haendler 2025 same-half-hour periodicity
(FAIL); Zarattini-Aziz-Barbon noise-band momentum (known family); Jin et al. JFM; Li-Sakkas-Urquhart intraday TSMOM (same
first/last half-hour family); Lou-Polk-Skouras / Yu-Rentzler-Wolf overnight-intraday reversal (gap fades FAIL, w2_yrw_signs);
Boyarchenko-Larsen-Whelan overnight drift / "market return around the clock" European open (time_of_day_grid.cpp found the
18:00 → 07:30 long); Soebhag-Baltussen-Da end-of-day reversal (reversal set); 1-5 min tape autocorrelation (FAIL);
volatility-managed sizing (a sizing rule, not an entry — vol_trend_model.cpp size models already tested).
Not testable with our data: option order imbalance in the first 10 min (KAIST thesis — needs options trades), MOC imbalance,
dealer gamma, Takahashi arXiv 2112.13213 one-second BBO order-flow imbalance (horizon seconds), MM inventory directly
(no dealer position data — only the order-flow proxy in #5). Quantpedia "weakening morning order flow" (SPY, holds overnight,
not peer-reviewed) is out of lane.

## Tests (27 variants)

edge_lab specs (`research/ideas/m1_*.json`, 5 specs, 20 variants), stop 0.25 ATR unless stated, flat 15:55, one trade a day:
- `m1_jump_rev` — scan 1-min bars 10:00-15:00 on days that are not FOMC / CPI / PPI / NFP: the last completed 1-min bar's
  |close − open| ≥ J × the previous 30 one-minute bars' true range (J 3 / 5), neg = 1 only down jumps (0 / 1) → fade; stop = the
  jump size; no target; max 60 minutes. (4)
- `m1_jump_news08` — 08:31 on CPI / PPI / NFP days: the 08:30 bar's |close − open| ≥ j × ATR (j 0.05 / 0.10) → fade;
  target 0 / 1R; max 60 minutes. (4)
- `m1_cgw_vol` — at each 30-min boundary 10:30-15:00: the last 30-min bar moved ≥ k ATR (k 0.10 / 0.20) and its volume ÷ the
  20-day norm for that window (from rvol / cvol) is ≥ 1.3 → FOLLOW (side +1) or ≤ 0.8 → FADE (side −1); max 30 minutes. (4)
- `m1_nagel_vix` — at each 30-min boundary 10:30-15:00, VIX (prior close) ≥ v (20 / 25), last 30-min bar moved ≥ k ATR
  (0.10 / 0.20) → fade; max 30 minutes. (4)
- `m1_ofi_30` — flow days (2023-03+), at each 30-min boundary 10:30-15:00: |aggressor delta| of the last 30-min bar ≥ q × its
  volume (q 0.05 / 0.10) → follow (side +1, Chordia-Subrahmanyam) or fade (side −1, inventory pressure); max 30 minutes. (4)

Scratch simulator (prior-day intraday statistics edge_lab cannot express; round 1's sims.py loader / walk-forward / trade-file
format, entries at the open of the decision bar, NO stop, 1 R = 0.5 ATR in readiness; thresholds = terciles of the TRAILING 250
sessions, i.e. known before the day):
- S-RSK: yesterday's realized skewness of 78 five-minute RTH returns. Variants: both (long bottom tercile / short top tercile)
  and long-only, each 09:30 → 15:55 and 09:30 → 12:00. (4)
- S-SJV: signed jump variation (RS⁺ − RS⁻) / RV from 5-min returns. Variants: yesterday's → today 09:30 → 15:55, both sides
  (follow sign) and long-only (top tercile); today's 09:30-11:00 → 11:00 → 15:55, both sides. (3)

Total 27 variants.
Any RESEARCH-READY idea that is not the known family → 25K payout model as rounds 1-2 did (passers.py machinery).
S families whose R2 or R9 FAIL are not given the controls run.

## Results (appended after the run)
Run 2026-11-02 (scratchpad mass/academic/: elcut/ = in-sample edge_lab to 2024-12, el/ = full-history reports + wf trades,
sim/ = S-RSK / S-SJV trades (sims_m1.py), inputs.tsv, readiness/scorecard.md — readiness.cpp v2 compiled from the repo, nothing
in data/readiness touched). 27 variants as registered, nothing re-run or re-tuned.

| idea | in-sample edge_lab (to 2024-12) | best variant in-sample | readiness v2 WF 2011-24 (/yr) | R/trade, t | eras 11-15/16-20/21-24 (R) | holdout 2025-26 | controls dir/time/day | level (first failing gates) |
|---|---|---|---|---|---|---|---|---|
| m1_jump_rev | FAIL walk-forward | J=5 +0.44 pts (118) | 205 (15) | −0.190, −1.7 | −0.29 / +0.02 / −0.31 | 33, −0.10 R | 0.02/0.01/0.00 | NOT READY — R2 R3 R4 R5 … |
| m1_jump_news08 | FAIL screen | all 4 variants −5 … −7 pts | 64 (5) | −0.183, −1.9 | −0.21 / −0.15 / −0.19 | 23, −0.02 R | 0.23/0.15/0.20 | NOT READY — R1 R2 … |
| m1_cgw_vol | FAIL walk-forward | high-vol follow k 0.1 +0.51 pts (1,856) | 901 (64) | −0.003, −0.1 | +0.03 / −0.07 / +0.03 | 106, +0.09 R, t 0.8 | 0.90/0.94/1.00 | NOT READY — R2 R3 R4 R5 R9 |
| m1_nagel_vix | FAIL screen | all 4 negative (best −0.46) | 164 (12) | −0.070, −1.2 | −0.11 / −0.08 / −0.04 | 70, −0.10 R | 0.15/0.13/0.07 | NOT READY — R1 R2 … |
| m1_ofi_30 (2023-03+) | FAIL walk-forward | follow q 0.05 +0.92 pts (296) | 110 (2024 only) | −0.022, −0.4 | n/a (2023+ data) | 35, +0.08 R | 0.85/0.85/0.96 | NOT READY — R1 R2 … |
| S-RSK realized skew | — | long-only full day +3.7 pts (1,099) ≈ NQ drift | 1,232 | +0.051, 1.3 | +0.06 / +0.09 / −0.02 | 148, −0.16 R, t −1.5 | not run | NOT READY — R2 R3 R4 R6 R9; ES WF −351 pts, late −2,395 |
| S-SJV signed jumps | — | morning SJV → afternoon +1.4 pts (2,193) | 1,295 | −0.041, −1.3 | −0.09 / −0.08 / +0.02 | 219, +0.06 R | not run | NOT READY — R2 R3 R4 R6 R9; ES WF −265 pts |

**Nothing is RESEARCH-READY → no 25K simulation run.** Notes, NOT trade rules (post-hoc, would need their own pre-registration):
- m1_jump_news08: FADING the 08:30 release bar loses 5-7 pts/trade in every variant, i.e. the release move continued into
  09:30 — consistent with the ledger's "08:30 news into the open" work, not a new family.
- S-SJV prev_long: yesterday dominated by UP semivariance → today −2.6 pts vs drift — the opposite sign of Bollerslev-Li-Zhao
  at the daily horizon; S-RSK long-only is drift.
- m1_ofi_30: q 0.10 fade +10.1 pts on 24 trades / follow −12.2 — too few to read; the 30-min imbalance at q 0.05 is a coin flip.
- m1_cgw_vol: the controls are close (0.90/0.94/1.00) but the walk-forward is −0.003 R; the volume conditioning does not split
  continuation from reversal on NQ 30-min bars.
