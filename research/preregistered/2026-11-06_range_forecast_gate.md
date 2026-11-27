# 2026-11-06 — Forecast session size: gate and size our strategies by it (written before the run)

Founder: "test all" (after 2026-11-06_session_patterns.md: session SIZE is forecastable and replicates; direction is not). Read-only;
research/programs/range_forecast_gate.py. NQ 1-minute bars 2010-07 → 2026-11-05, edge_lab ATR (inputs_20261106), CBOE VIX.

## Forecast (fitted on 2010-18 only, applied unchanged to 2019-26)
OLS on log(RTH range ÷ ATR) of the day.
M_OPEN (known at 09:30, for strategies entering ≥ 09:30): London range ÷ ATR, London volume ÷ its 20-session mean, Asia range ÷ ATR,
VIX 5-session change, prior RTH return ÷ ATR, prior RTH close location (IBS), 5-day return ÷ ATR, |gap| ÷ ATR, Monday.
M_EVE (known at 16:00 of the signal day, for the 18:00 hold): that day's RTH range ÷ ATR, its volume ÷ 20-session mean, VIX 5-session
change, its return ÷ ATR, its IBS, 5-day return ÷ ATR, the next day is Monday. Reported: out-of-sample R² on 2019-26.

## G1 Gate (decisive, per strategy)
Strategies: FLAGS (arm D, out/flag_tf_series/tf_12345.csv, R/trade), PAIR, CASCADE, GOR (R/trade), WEAK (day-only, net ÷ 0.2 ATR), HOLD
(the Globex weakness hold, $/MNQ). BIG = forecast in the top tercile (cut on 2010-18 forecasts). PASS: BIG − rest per trade > 0 in BOTH
2019-22 and 2023-26 and within-year label-permutation p ≤ 0.0083 (Bonferroni over 6). A pass → a paper "only on forecast-big days" or
size-up variant.
## G2 Size by the forecast (risk-equalised; decisive for the lineup)
Each day's position scaled by f = clip(median 2010-18 forecast ÷ that day's forecast, 0.5, 2) — fewer contracts on days forecast big,
more on quiet ones, the same expected $ swing. The audited Lucid model (50 % add-on, DLL on, fee $90.20): L8 (M · M · C · W) and
M · M · C · H(2) fixed vs scaled, 50 % and 0 % edge, 2019-24 and 2025-26 (windows ending by 2026-01-28). Adopted as a paper candidate
only if P(never) falls ≥ 3 points in BOTH periods and P(paid ≤ 6 months) does not fall, at 50 % edge, and the zero-edge rows do not
show the same gain.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/range_forecast_gate.py → out/range_forecast_gate.txt).
Forecast quality: M_OPEN R² 0.220 in-sample / **0.184 out-of-sample** 2019-26; M_EVE 0.161 / 0.134 — the size forecast is real and holds.
**G1: all six FAIL.** BIG − rest per trade 2019-22 / 2023-26: FLAGS −0.69 / −0.38 R (worse on forecast-big days, p 0.99 for "better"),
PAIR +0.04 / −0.22, CASCADE −0.04 / −0.12, GOR −0.04 / +0.04, WEAK +0.13 / −0.15, HOLD −$45 / +$6 per MNQ. In 2010-18 most were
positive (FLAGS +0.32, CASCADE +0.23, WEAK +0.58) — the same 2010-18-only shape again. A bigger forecast session does not make our trades
better per unit of risk (their stops and targets already scale with the move).
**G2 FAIL** by the rule: risk-equalised sizing lowers P(never) in 2019-24 (L8 9 → 7 %, M·M·C·H(2) 10 → 8 %) but RAISES it in 2025-26
(27 → 30 %, 17 → 20 %) and cuts the 2025-26 median net; the zero-edge rows improve as much or more (L8 29 → 22 %, 47 → 40 %) — a
mechanical variance effect, not edge. Fixed size stays.
