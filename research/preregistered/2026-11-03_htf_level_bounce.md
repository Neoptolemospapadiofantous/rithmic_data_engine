# 2026-11-03 — Higher-timeframe trend as context for VWAP / volume-profile level touches ("pullback to value in a trend")

Written BEFORE the run. Founder: "what are we taking into account for context — use higher timeframe possibly". The level probability map
(same day) used only TODAY's context and found touches are coin flips. This adds the higher-timeframe trend with FIXED rules (no cell search).
Same events as level_probability_map.py (15 levels incl. overnight POC/VA, first touch per level per 30 min, 09:35-15:00, entry next bar
open, symmetric barrier ± k ATR, k ∈ {0.10, 0.20}, one position at a time, ≤ 3 trades/day). Program `research/programs/htf_level_bounce.py`.

## Higher-timeframe trend (known before the touch)
- DAILY: +1 if the prior RTH close > its 20-session mean AND that mean is above its value 5 sessions earlier; −1 for the mirror; else 0.
- 60-MINUTE: hourly closes from the continuous 1m series (all sessions); +1 if the last COMPLETED hour's close > its 20-hour EMA AND the
  EMA rose over the last 3 hours; −1 mirror; else 0.

## Rules (fixed now) — take the BOUNCE only when its direction agrees with:
A. the daily trend; B. the 60-minute trend; C. both. Mirror read (for comparison, not a candidate): bounce AGAINST both.
3 rules × 2 k = 6 reads.

## Cost / bar
Real 1.36 pts per MNQ round trip at that day's price + 0.5 on stops, shown at today's size; v2 view shown. PASS if on 2011-24: t ≥ 3,
PF ≥ 1.2, mean > 0 in 2011-18 and 2019-24, holdout 2025-26 > 0, random-direction control ≥ 95 % (400 draws), ≥ 20 trades a year.

## Results (appended after the run)
Run 1 (as written, ~09:10 ET; out/htf_level_bounce.txt): FAIL, 0/6. Bounce rate 49.4-51.2 % with the daily trend, the 60-minute trend or
both — and 48.5-51.6 % AGAINST both. Net −7.9 to −8.9 pts/trade at real cost (v2 −1.4 to −2.0), every read and every era negative.
The higher-timeframe trend does not change what happens at a level.

## Amendment 1 (founder: "and test 1R"; written before run 2)
The barrier test above was already 1:1 (stop = target distance from the entry). Run 2 tests 1R with a STRUCTURAL stop: stop just beyond
the touched level (level ∓ s × ATR, s ∈ {0.05, 0.10}), target = entry + the same distance (1R), same events, same rules A/B/C + mirror and
also ALL touches (no HTF rule); skip if the entry is already beyond the stop. Same costs and bar. 5 rules × 2 s = 10 reads.
Run 2 (Amendment 1, 1R with a structural stop; out/htf_level_1r.txt): FAIL, 0/10. Win rate at 1R: 45.4-46.4 % with the stop 0.05 ATR
beyond the level, 48.5-50.3 % with 0.10 ATR — below the 50 % a 1R trade needs BEFORE cost, with or without the daily / 60-minute trend,
and the same against the trend. Net −8.1 to −9.2 pts/trade at real cost (v2 −1.2 to −2.2). A tight stop beyond the level is run through
more often than the target is reached (the same finding as 2026-11-02 level_entries).
