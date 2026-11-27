# ORB with a model that predicts the break — 2026-11-04

Founder: "test orb with a model that predicts the break". Pre-registration (written before any run, with one disclosed
amendment): `research/preregistered/2026-11-04_orb_break_model.md`. Program: `research/programs/orb_break_model.py`
(`flock /tmp/mm_research_heavy.lock nice -n 10 python3 research/programs/orb_break_model.py`, ~20 min, deterministic seed).
Output: `research/programs/out/orb_break_model.txt` (first run with a true-range ATR, superseded:
`out/orb_break_model_trueatr.txt` — same verdict, 0 of 30).

## Verdict

**FAIL — 0 of 30 cells pass in-sample (walk-forward 2013-24). The sealed 2025-01 → 2026-10 holdout was NOT opened.**

- A model CAN predict which side breaks first (AUC 0.78-0.84, 71-76 % accuracy) — but almost all of it is one mechanical
  feature: where the price sits inside the range at the decision time (`rpos`, permutation importance 0.23-0.26 AUC; every other
  feature < 0.007). Price near the top of the range breaks the top first. That says nothing about whether the break pays: taking
  only the breaks on the predicted side (R1) or the predicted side's break (R2) nets −1.8 … −0.3 pts per trade, the same as the
  plain ORB.
- Follow-through vs fake-out — the part that would make money — is NOT predictable: AUC 0.509-0.538 on 31-35 features.
- The best cells (ORB15 "confident agree" R3, +4.8 / +5.0 pts/trade; ORB15 GBM follow-through R4/R5 +3.1 / +3.7) all fail the
  same way: t 0.9-1.3 (need 3.0), 2013-18 negative, they do not beat random direction at 99 % (95-96 %), and they earn LESS
  than the plain gap-side ORB of the same range (+5.5 ORB15, +6.9 ORB30), which needs no model.
- **New or the known family?** Not new. What little the model adds is the opening-move family: the follow-through model's
  useful features are the side-oriented gap / overnight position / straightness / prior-day body, and the "gap side" rule alone
  does at least as well. Note also: the gap does NOT predict which side breaks first (gap side = first break on 47-50 % of gap
  days) — the gap-side ORB's edge is in what happens AFTER the break, not in the break.

## Setup (as pre-registered)

NQ RTH, opening range m = 5 / 15 / 30 min from 09:30. Break = first 1-min close beyond the range in bars T … 11:59, filled at
the next bar's open; stop = the other side of the range (≥ 0.05 ATR), target +1R, else flat 15:55; one trade a day.
Targets: (a) side of the first break; (b) the first-break trade nets > 0 R. Model A features at T (gap ÷ ATR [NaN in the roll
window], overnight range / position, prior-day IBS / range / body, prior VIX + 1-day change, range width / return / close
position / 1-min straightness, opening volume vs 20 days, aggressor delta **2023-03+ only**, ES return and NQ−ES, pre-open lean,
weekday); model B adds side-oriented copies and the break bar (minutes to break, bar size, overshoot, delta, VWAP side).
Models: depth-2 boosted trees with edge_lab meta's settings (sklearn HistGradientBoosting, 150 × 0.05, leaf 60, 10 bins) and an
L2 logistic baseline. Walk-forward by calendar year: train on every day before year Y (from 2010-07), test Y = 2013 … 2024.
Rules: R1 agree, R2 predicted side's break, R3 agree + confidence ≥ training median, R4 follow-through p ≥ training median,
R5 = R1 ∧ R4. Costs = readiness v2 at today's size: gross × ATR_today/ATR_day − (0.91 + 0.45 + k·ATR_today [k 0.010 on a 10:00
fill, else 0.002] + 0.5 on a stop); ATR_today = 329.4 (edge_lab's 14-RTH-range ATR on the cache's last day; readiness quotes
307.4 for 10-15). "raw@1.0" = era points − 1.0 pt (edge_lab cost).

The 10:00 cost recheck (`research/cost_1000_recheck_2026-11-04.md`) found NO live fills at 10:00 to measure, so there is no
separate measured cost to report; the readiness model stays. One deviation, in the strategy's favour: the program charges the
10:00 term only on a 10:00 fill, while readiness.cpp also charges it on 10:01 — so ORB30 breaks on the 10:00 bar (filled 10:01)
are slightly under-charged here. It cannot change the verdict: even at raw 1.0 pt per trade no cell reaches t 1.5.

## Target quality, OOS 2013-24

| m | model | (a) first-break side AUC | (a) accuracy | (b) follow-through AUC | (b) base win rate |
|---|---|---|---|---|---|
| 5 | GBM | 0.779 | 71.5 % | 0.509 | 49.7 % |
| 5 | LOGIT | 0.780 | 71.0 % | 0.513 | 49.7 % |
| 15 | GBM | 0.788 | 71.8 % | 0.538 | 49.2 % |
| 15 | LOGIT | 0.794 | 72.4 % | 0.525 | 49.2 % |
| 30 | GBM | 0.834 | 75.5 % | 0.531 | 49.1 % |
| 30 | LOGIT | 0.838 | 75.9 % | 0.529 | 49.1 % |

Top features (GBM, OOS AUC drop): (a) `rpos` 0.227 / 0.264 / 0.259 for m 5/15/30, next best ≤ 0.0065. (b) m5 overnight range
0.016; m15 straightness × side 0.008, overnight position × side 0.007, prior-day body 0.007, gap × side 0.007; m30 break-bar
size 0.008, prior-day body 0.006, gap 0.005.

## P&L, OOS 2013-24 (pts per trade at today's size after today's cost)

Baselines:

| m | plain ORB (C0) | gap-side ORB (no model) |
|---|---|---|
| 5 | −2.77 (3,010; t −1.66; 5/12 yrs) | −0.24 (995) |
| 15 | −3.68 (2,970; t −1.62; 4/12) | **+5.47** (1,028; t 1.40; 7/12) |
| 30 | −2.72 (2,850; t −1.03; 5/12) | **+6.91** (1,000; t 1.51; 8/12) |

Model cells (all 30 in the output file; the ones above zero shown here). C1 = random direction at the same entry (2,000 seeds),
C2 = shuffled-label refits beaten (of 20), C3 = random skip at the same rate per year (2,000 draws).

| cell | n (/yr) | mean | raw@1.0 | PF | exp R | t | yrs + | 13-18 | 19-24 | 2× cost | C1 | C2 | C3 | gap overlap | fails |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| m15 LOGIT R3 | 1,233 (103) | +4.97 | +1.35 | 1.09 | +0.036 | 1.28 | 8/12 | −1.28 | +11.01 | +2.75 | 96.4 % | 20 | 99.9 % | 37 % | PF, expR, C1, eras, t |
| m15 GBM R3 | 1,223 (102) | +4.76 | +1.68 | 1.08 | +0.039 | 1.20 | 7/12 | −2.51 | +11.89 | +2.54 | 96.0 % | 17 | 100 % | 35 % | PF, expR, C1, C2, eras, t |
| m15 GBM R5 | 1,251 (104) | +3.71 | +2.72 | 1.07 | +0.048 | 1.01 | 5/12 | −5.64 | +11.98 | +1.48 | 95.3 % | 18 | 99.5 % | 43 % | PF, C1, C2, years, t |
| m30 GBM R5 | 1,214 (101) | +3.47 | +2.59 | 1.06 | +0.028 | 0.86 | 7/12 | −6.44 | +10.51 | +1.29 | 91.7 % | 17 | 95.2 % | 43 % | all but 2× cost |
| m15 GBM R4 | 1,503 (125) | +3.05 | +2.06 | 1.06 | +0.042 | 0.93 | 6/12 | −5.92 | +11.08 | +0.81 | 95.0 % | 20 | 99.9 % | 45 % | PF, C1, years, t |
| m30 LOGIT R3 | 1,252 (104) | +2.32 | +1.08 | 1.04 | +0.009 | 0.53 | 7/12 | −5.68 | +11.35 | +0.14 | 85.7 % | 14 | 97.2 % | 38 % | |
| m30 GBM R4 | 1,437 (120) | +1.94 | +1.89 | 1.03 | +0.023 | 0.53 | 6/12 | −7.73 | +8.79 | −0.25 | 85.4 % | 20 | 92.8 % | 42 % | |
| m30 GBM R3 | 1,282 (107) | +1.47 | +1.09 | 1.02 | +0.016 | 0.34 | 6/12 | −6.46 | +10.18 | −0.70 | 77.8 % | 10 | 93.4 % | 37 % | |
| m15 LOGIT R5 | 1,269 (106) | +1.29 | +0.22 | 1.02 | +0.013 | 0.37 | 5/12 | −2.78 | +5.08 | −0.96 | 86.0 % | 18 | 97.5 % | 44 % | |
| m30 LOGIT R5 | 1,290 (108) | +1.26 | +1.99 | 1.02 | +0.020 | 0.32 | 6/12 | −7.08 | +8.71 | −0.93 | 82.0 % | 15 | 91.8 % | 43 % | |
| m30 LOGIT R4 | 1,521 (127) | +0.86 | +1.74 | 1.01 | +0.014 | 0.24 | 6/12 | −8.47 | +9.29 | −1.32 | 80.5 % | 20 | 94.5 % | 42 % | |

Every R1 / R2 cell (the "predict the side and take it" rules) is −1.8 … −0.3 per trade; every m5 cell is negative.
Pass needed: n ≥ 150, PF ≥ 1.15, exp ≥ +0.08 R, > C0, C1 ≥ 99 %, C3 ≥ 99 %, C2 ≥ 19/20, ≥ 60 % years and both eras > 0,
t ≥ 3, 2× cost > 0. No cell gets past PF / t / the 2013-18 era. All cells beat the (negative) plain ORB and most beat the random
skip — because ANY tilt toward the opening-move side does — but none beats the gap-side ORB that needs no model.

Per year, the best cell per range vs plain and gap side (pts/trade):

| year | m15 plain | m15 gap side | m15 LOGIT R3 | m30 plain | m30 gap side | m30 GBM R5 |
|---|---|---|---|---|---|---|
| 2013 | −6.79 | −3.50 | −23.55 | −10.77 | −15.88 | −10.56 |
| 2014 | −7.69 | +22.92 | +11.61 | −12.78 | +17.98 | −7.87 |
| 2015 | −12.93 | +4.65 | −3.32 | −8.09 | +4.42 | −2.85 |
| 2016 | −12.81 | +7.47 | −6.58 | −14.80 | −8.57 | −12.78 |
| 2017 | −14.75 | −6.27 | +1.68 | −8.12 | −1.34 | +2.27 |
| 2018 | −7.22 | −1.69 | +10.81 | −6.76 | +1.89 | −5.44 |
| 2019 | +5.66 | +1.62 | +26.58 | +2.07 | +7.45 | +17.08 |
| 2020 | −12.32 | −1.51 | −8.40 | −13.93 | −10.57 | +1.15 |
| 2021 | +15.18 | +23.44 | +25.73 | +12.57 | +38.73 | +22.03 |
| 2022 | −0.31 | −1.64 | +5.92 | +11.94 | +11.99 | +11.50 |
| 2023 | +1.24 | +9.08 | +9.93 | +5.21 | +9.92 | +0.10 |
| 2024 | +7.44 | +10.40 | +4.61 | +10.20 | +24.53 | +12.57 |

## Holdout

Not opened: the pre-registration allows one look only for a cell that passes in-sample, and none did. 2025-01 → 2026-10 stays
sealed for any future re-specification (which must be a new id and pass from scratch).

## What this closes

- "Predict the break, then take it" on NQ ORB 5/15/30: the break side is predictable (mechanically), the outcome after the break
  is not (AUC ≈ 0.52). Together with the 2026-10-18 regime study, the meta take/skip study and H16, the ORB has now been tried
  with rules, regimes, a take/skip model and a break model — only the gap side survives, and it does not need a model.
- Do not re-run with more features or bigger models on the same 1-min OHLCV: target (b)'s AUC is the ceiling problem, not the
  learner (GBM and logistic agree to ±0.01).
