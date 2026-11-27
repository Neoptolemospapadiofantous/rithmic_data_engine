# 2026-11-06 — Gap-side wick flags: battery 11, two published filters not yet run on this rule (written before the run)

Founder: "search case studies from online". Most published ideas are already tested here (2026-10-22_external_ideas.md: Arévalo et
al.'s quarterly stop/target re-fit FAIL, kernel detector FAIL; 2026-10-31_noise_band_momentum.md as a standalone strategy; first → last
half hour in 2026-11-02_web_ideas_2.md). Not yet applied to arm D's gap-side wick flags:
L1 ARÉVALO ET AL. 2017 TREND FILTER (Expert Systems with Applications, doi:10.1016/j.eswa.2017.03.028): take a flag only if the last
   completed 1-minute close is on the flag's side of BOTH the 15-minute EMA(50) (RTH 15-minute closes, carried across days) and the
   daily EMA(10) of prior RTH closes.
L2 ZARATTINI-AZIZ-BARBON NOISE AREA ("Beat the Market", 2024): take a flag only if the last completed 1-minute close is outside the
   noise area on the flag's side — upper = max(09:30 open, prior close) × (1 + σm), lower = min(…) × (1 − σm), σm = mean over the prior
   14 sessions of |close at minute m ÷ that session's open − 1|.
Base = out/flag_battery2/base_feat.csv (1,452 trades), net R at today's cost. Read-only; research/programs/flag_battery11.py.
PASS (each; 2 tests → p ≤ 0.025): kept − dropped ≥ +0.15 R per trade in BOTH 2019-22 and 2023-26, > 0 in 2010-18, within-year
permutation p ≤ 0.025 on 2019-26, dropped trades' total R on 2019-26 ≤ 0. A pass → paper variant only.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_battery11.py → out/flag_battery11.txt). **Both FAIL.**
- L1 dual EMA agrees: kept − dropped −0.51 / −0.03 / +0.49 R (2010-18 / 2019-22 / 2023-26); pooled 2019-26 +0.23, p 0.22; dropped total
  +38.5 R. The filter keeps 79 % of flags and helps only in 2023-26.
- L2 outside the noise area: +0.42 / −0.17 / +0.40; pooled +0.08, p 0.40; dropped total +32.1 R. 88 % of gap-side flags already sit
  outside the noise area — the gap side mostly IS the published trend-day signal.
