# 2026-10-31 — Noise-band intraday momentum (Zarattini, Aziz & Barbon 2024, "Beat the Market", SFI RP 24-97) on NQ and ES
Founder: "search online for an edge", "daily", "there has to be". Rules as published, written before the run:
- sigma(t) for minute t = mean over the prior 14 sessions of |close(t) / open(09:30) − 1|.
- Upper band = max(open, prior close) × (1 + sigma(t)); lower band = min(open, prior close) × (1 − sigma(t)).
- Decisions only at HH:00 and HH:30 from 10:00 to 15:30, on the minute's close; fills at the next minute's open.
- Flat: long when price > upper band, short when < lower band. In a trade: exit (or reverse) at a check when price is back across
  the stop = max(upper band, VWAP) for longs / min(lower band, VWAP) for shorts. Everything flat at the 15:59 close.
- 1 contract (points), costs NQ 1.0 / ES 0.35 pt per round trip (edge_lab standard). Results per day in points and as $ per micro.
- Discovery 2011–2024, holdout 2025–2026 once. Control: the same entry/exit times with the side reversed (does direction matter?).
PASS = net > 0 in each of 2011-18 / 2019-24 / 2025-26 on NQ, t ≥ 2.0 over 2011-24, and the reversed side loses. ES reported as confirmation.

## Results (out/noise_band.txt; raw points per session, 1 contract)
NQ: 2011-18 +0.73 pts/day (t 1.51) · 2019-24 +5.21 (t 2.84) · 2025-26 +1.84 (t 0.25); 2011-24 t 3.17; reversed side −2.49 / −6.94 / −3.60;
0.88 trades a day, a trade on ~60 % of days, 40–46 % winning days. → **PASS** by the rule (positive in all three, t ≥ 2, reversal loses),
but 2025-26 is weak (t 0.25). ES: +0.01 / +0.90 / −0.97 → fails 2025-26 (confirmation weak). Per MNQ: ≈ $1.5 / $10.4 / $3.7 a day.
Same opening/intraday-momentum family as the gap retest and the 10:00 rules (not an independent edge).

## Validation (founder: "validate") — written before these runs
V1 per-year net (NQ) · V2 day-block bootstrap 95 % CI of pts/day 2011-24 and 2019-26 · V3 long vs short contribution · V4 cost ×1.5 / ×2
· V5 entries/exits one minute late · V6 neighbours: lookback 10 / 20 days, checks every 15 / 60 min · V7 the same rule, frozen, on the 7
untouched HistData CFDs (DAX, FTSE, Nikkei, Euro Stoxx 50, CAC, ASX, Hang Seng; local cash sessions; no volume → VWAP = equal-weight
typical price; cost 0.003 × the prior day's range ≈ NQ's 1 pt) + calibration Nasdaq / S&P CFDs.
VALIDATED = V2 2011-24 CI > 0, V4 ×1.5 still > 0 over 2011-24, V5 and every V6 neighbour > 0 over 2011-24, and V7 pooled untouched > 0
with ≥ 3 of 7 markets positive. Otherwise: "real on NQ, not general" or "fragile".

## Validation results (out/noise_band_validate.txt) — VALIDATED by the rule, with a time caveat
V2 2011-24 mean +2.59 pts/day, 95 % CI [+1.17, +3.80]; 2019-26 +4.27 [+1.12, +7.46]. V3 longs +1.65 / shorts +0.94 (2011-24).
V4 cost ×1.5 +2.17 (t 2.61), ×2 +1.76 (t 2.11). V5 one minute late +2.43. V6 lookback 10/20 +2.11/+2.61, checks 15/60 min +2.23/+2.70
(all 2011-24; 2025-26 mixed −6.89 … +5.53). V7 untouched: Nikkei t 3.15, Hang Seng t 3.37, ASX t 1.94, DAX +0.23, FTSE −0.67, CAC −1.19,
Euro Stoxx −0.77 → 4/7 positive, pooled t 2.10; calibration Nasdaq / S&P CFDs t 3.56 / 2.56. Per year NQ: ≈ 0 in 2011-17, +1 … +12
pts/day 2018-25, 2026 YTD −9.0 → 9/16 years positive. Real and general (Asia confirms, Europe does not), but the edge lives in 2018+.
