# 2026-10-31 — Gap retest on markets the research never touched (founder: "I want to be sure of our edge" → "yes")

Written BEFORE any data was downloaded. The rule is FROZEN exactly as configured live (config/lucid_config.json); nothing is
tuned on these markets. Purpose: an independent test of the opening/gap-direction effect — NQ and ES were used to build it.

## Data
Dukascopy free historical 1-minute BID candles (index CFDs, `datafeed.dukascopy.com/.../BID_candles_min_1.bi5`), UTC → exchange
local time with DST (zoneinfo). Markets and cash sessions (local time):
| market | Dukascopy id | session | flat |
|---|---|---|---|
| Dow (YM-like) | USA30IDXUSD | New York 09:30–16:00 | 15:55 |
| Russell 2000 (RTY-like) | USSC2000IDXUSD (if available) | New York 09:30–16:00 | 15:55 |
| DAX | DEUIDXEUR | Frankfurt 09:00–17:30 | 17:25 |
| Nikkei 225 | JPNIDXJPY | Tokyo 09:00–15:00 (15:30 from 2024-11-05) | close − 5 min |
| FTSE 100 | GBRIDXGBP | London 08:00–16:30 | 16:25 |
Calibration (NOT counted, checks the CFD data against our futures results): USATECHIDXUSD (≈ NQ), USA500IDXUSD (≈ ES).
Span: from the first year each instrument has data through 2026-10-30.

## Rule (frozen; times relative to the local cash open S)
ATR = mean of the 14 prior cash-session ranges. Gap = open(S) − prior cash close. |gap| ≥ 0.1 ATR sets the side (up = long only).
Opening range = high/low of S … S+14 min. Scan completed 5-minute bars ending S+20 … S+4h30; long when a bar's low ≤ OR high and it
closes > OR high (short mirror at the OR low). Enter at the next minute's open; stop 0.35 ATR (0.25 ATR reported too); target 2R;
flat at the close − 5 min; one trade per day. Sessions with < 80 % of their expected minutes (half-days, data holes) are skipped
and not used for ATR / prior close. Inside a minute the stop counts before the target.
**Cost:** 0.005 × ATR per round trip (NQ's 1.0 pt ≈ 0.003 ATR today; conservative for CFD spreads).

## Pass rule
Per market (stop 0.35 ATR): **PASS** = ≥ 100 trades, mean R > 0, t ≥ 2.0, and beats random direction (same trades, coin-flip
side, 1,000 seeds) in ≥ 95 %.
**Overall:** CONFIRMED when ≥ 3 of the 5 untouched markets PASS and the pooled untouched trades (each trade one observation)
have t ≥ 3. 1–2 PASS = weak support. 0 = NOT confirmed (the NQ result is then most likely NQ-specific or luck).
Reported always: per market n, win %, PF, mean R, t, by year and 2025-26 separately.

## Amendment 1 (2026-10-31, before ANY data was analysed — the Dukascopy feed started refusing requests after ~6 files)
Source switched to **HistData.com free 1-minute ASCII bars** (index CFDs; timestamps EST = UTC−5 all year, no DST; no volume —
every listed minute counts as data). HistData has no Dow / Russell; the untouched set becomes SEVEN markets:
DAX (GRXEUR, Frankfurt 09:00–17:30), FTSE 100 (UKXGBP, London 08:00–16:30), Nikkei 225 (JPXJPY, Tokyo 09:00–15:00, 15:30 from
2024-11-05), Euro Stoxx 50 (ETXEUR, 09:00–17:30 CET), CAC 40 (FRXEUR, Paris 09:00–17:30), ASX 200 (AUXAUD, Sydney 10:00–16:00),
Hang Seng (HKXHKD, Hong Kong 09:30–16:00). Calibration (not counted): SPXUSD (≈ ES), NSXUSD (≈ NQ). Rule, cost and per-market
PASS unchanged. **Overall CONFIRMED = ≥ 3 of the 7 PASS and pooled t ≥ 3** (the European four are correlated — reported as a
block too). Weak support = 1–2 PASS; NOT confirmed = 0.

## Amendment 2 (2026-10-31, after the first run FAILED CALIBRATION — data fix only, rule untouched)
The first run read HistData's clock as fixed EST (UTC−5). The calibration markets exposed it: the Nasdaq CFD showed −0.016 R on
2,341 trades vs NQ futures +0.12 R on 1,352. Checked directly: the US-open volatility spike sits at 09:30 on the FILE clock in both
January and July (DAX's 09:00 open at 03:00 in both) → the files are New York LOCAL time with DST. Fixed (America/New_York → UTC →
exchange time). First-run numbers are void (kept in out/gap_retest_untouched_run1_badclock.txt). Rule, cost and pass rule unchanged;
the run counts only if calibration now reproduces the futures (NQ-CFD mean R > 0 and close to the NQ futures +0.12 R).

## Results (amendment 2 run; out/gap_retest_untouched.txt)
Calibration REPRODUCES the futures: Nasdaq CFD +0.096 R, t 3.65, 2,007 trades (NQ futures +0.12 R, t 3.65); S&P CFD +0.052 R, t 2.06
(ES +0.07). Untouched (stop 0.35 ATR, cost 0.005 ATR): Nikkei +0.064 R t 2.28 PASS · Hang Seng +0.050 t 1.78 · CAC +0.036 t 1.33 ·
Euro Stoxx (to 2019) +0.022 · FTSE +0.008 · DAX +0.005 · ASX −0.014. **1 of 7 PASS, pooled +0.023 R, t 2.12 → WEAK SUPPORT.**
2025-26: Nasdaq CFD −0.017, S&P +0.022, untouched mostly ≈ 0 (ASX −0.144). Reading: the gap-direction effect is strongest on US
tech, faint elsewhere, and ≈ 0 everywhere in 2025-26.
