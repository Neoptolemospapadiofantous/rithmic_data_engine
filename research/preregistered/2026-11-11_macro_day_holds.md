# Macro day holds on 1 MNQ (pre-registered 2026-11-11, before any run)

Founder: "doesnt have to be 1 NQ it can be 1 MNQ hold a day. just want more macro strategies".

## Known before (do not re-litigate)
Day holds that already exist: weakness × VIX (buy the open, sell 15:55 after a weak close on VIX ≥ 20 — S1 PASS), weak_day_long,
monday_long. Today: macro inputs with a SMALL bracket 0/11 (2026-11-11_macro_win_days.md); monthly direction 0/24. New here: the same
macro inputs held for the WHOLE session, judged against random days held the same way.

## Trade
Decision at the 09:30 open from information known before it; enter at the 09:30 open, hold to 15:55, no stop (a day hold), one trade.
Cost: 1 MNQ measured $1.82 a round trip = 0.91 NQ pt (edge_lab cost NQ 0.91). from 2010-07, to 2024-12-31 (2025-26 sealed).
Claims: direction + DAY (the day filter must beat random days, which also removes NQ's upward drift from long-only rules).

## Specs (research/ideas/mhold_*.json)
1 mhold_vts_back   VIX / VIX3M ≥ k (1.0, 1.05) → long
2 mhold_vvix       VVIX ≥ k (110, 120) → long
3 mhold_vixspike   VIX up ≥ k yesterday (10 %, 15 %) → long
4 mhold_vixcrush   VIX down ≥ k yesterday (5 %, 8 %) → long
5 mhold_y10        |10-year change| ≥ k bp (5, 8) → against the yield move
6 mhold_usd        |dollar change| ≥ k % (0.4, 0.6) → against the dollar
7 mhold_tom        turn of the month (last day, first k = 2 / 3 days) → long
8 mhold_prehol     day before a holiday → long
9 mhold_fomc       FOMC day → long
10 mhold_bigdown   yesterday's move ≤ −k ATR (0.5, 1.0) → long (short-term reversal)
11 mhold_bigup     yesterday's move ≥ +k ATR (0.5, 1.0) → short (fade)
12 mhold_opex      monthly options-expiry Friday → long

## Verdict (fixed now)
A spec PASSES on edge_lab's full gate set (screen, walk-forward, controls on dir + day, robustness, prop fit). 12 specs → a lone pass
with walk-forward t < 2.9 is a candidate only. Passers get ONE look at the sealed 2025-26 holdout (≥ 20 trades, net > 0). Overlap with
the existing weakness / VIX legs is reported for every passer (share of its days that are also weakness-VIX days).

## Result 2026-11-11 (after the run; rules unchanged) — 0 of 12 pass, holdout stays sealed
edge_lab walk-forward 2011-24, 1 MNQ cost (0.91 pt), 09:30 → 15:55 hold (data/edge_lab/reports/mhold_*.md):
closest — mhold_vts_back +18.6 pts/trade (PF 1.38, 123 trades ≈ 9 a year, 56 % green, t 1.35; controls: day 100 %, time 100 %,
direction 94 % — 1 point short) and mhold_vvix +12.8 (PF 1.23, 271 trades, 60 %, t 1.26; direction 93 %): both the fear-day long the
weakness × VIX book already trades. Weak positives that fail controls: bigdown +5.9 (t 0.9), fomc +5.6 (47 trades, t 0.2), vixspike
+3.7, bigup (short) +2.7, y10 +2.1. Fail earlier: tom +1.5 (walk-forward), prehol −0.2, vixcrush −8.3, usd −7.0, opex −14.1.
