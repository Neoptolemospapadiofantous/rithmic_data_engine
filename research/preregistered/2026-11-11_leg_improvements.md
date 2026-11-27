# Improve the 12 legs / one non-lagging signal (pre-registered 2026-11-11, before any run)

Founder: "find more ideas to improve current strategies or find more non lagging strategies". Ledger searched first: never tested —
strategy-level on/off by recent results, the no-gap filter on the momentum legs, the 09:30 opening print as a signal. Program
research/programs/leg_improvements.py → out/leg_improvements.txt. Legs and daily $ series exactly as path_to_300.py (1 NQ per leg, $5),
2011-26; "fit" = 2011-19, "judge" = 2020-24, "recent" = 2025-26.

## T1 Strategy momentum (leg on/off from its own past)
Each leg trades on a day only if its own net over the previous L sessions (L = 60, 120, 250) is > 0 (computed from days before, no
look-ahead). Equal-weight 12-leg book with the switch vs without. PASS if the switched book's Sharpe beats the always-on book in BOTH
judge and recent, with max drawdown no worse, and fit not worse by > 10 %. 3 lookbacks → a lone pass is a candidate.

## T2 No-gap days off for the momentum legs
Legs cascade, cascade_noon, strong_open, mom_pullback, flag5, M10: skip a day when |09:30 open − prior close| < 0.1 day ATR. Per leg and
for the book. PASS per leg if net $/trade rises AND total $ falls by less than the share of days removed, in judge and recent.

## T3 Opening print (non-lagging)
The 09:30 1-minute bar: direction d = sign(close − open), relative volume rv = its volume / the median 09:30-bar volume of the previous
20 sessions. Signal when rv ≥ k (1.5, 2.0) and |close − open| ≥ m × day ATR (0.03, 0.06): enter in d at the 09:31 open; exits (a) stop
0.25 ATR, 2R, flat 15:55; (b) stop 0.25 ATR, flat 11:30. $5. 2 × 2 × 2 = 8 cells, controls: the same days with a coin side (200 seeds)
and the same rule on the 09:45 bar (lagging twin). PASS if net > 0 with t ≥ 2 in fit AND judge, recent > 0, beats the coin p95.
8 cells → a lone pass with t < 2.9 is a candidate only.

## T4 Time-of-day map (information)
Per leg, net $/trade by entry hour (09:30-10:00, 10-11, 11-12, 12-14, 14+), fit / judge / recent. A cut is only proposed if an hour
bucket loses in all three periods with ≥ 30 trades each.

## Result 2026-11-11 (after the run; rules unchanged) — out/leg_improvements.txt
T1 strategy momentum FAIL: always-on Sharpe 1.13 / 2.15 / 1.53 (fit / judge / recent); L = 60: 0.91 / 2.02 / 1.10; L = 120: 0.99 /
2.20 / 1.32; L = 250: 1.06 / 2.09 / 1.24 — switching legs off after a cold spell gives up more than it saves (recent worse in all).
T2 no-gap days off: PASS for so_cascade (per-trade +42→+49 / +186→+213 / +217→+266; keeps 96 / 94 / 106 % of the $ on 82-86 % of the
trades) and cascade_noon (+20→+27 / +170→+201 / +230→+305; 105 / 95 / 109 % of the $ on 80-82 %); FAIL strong_open (judge per-trade down),
mom_scan_3_pb (judge flat), flag5_trend (recent −88/tr), M10 (recent per-trade down). 6 legs tested → treat the two passes as candidates.
T3 opening print 0/8 FAIL: fit ≈ 0 (+11 to +30 $/tr, t ≤ 0.7) in every cell; judge positive on 52-66 trades (t 1.3-2.2) but recent
small and the coin control's p95 is not beaten; rv ≥ 2 leaves 0-3 trades after 2019.
T4 time-of-day map: no bucket loses in all three periods with ≥ 30 trades — no hour cut proposed. Weakest: mom_scan_3_pb 10:00-11:00
(−18 / −1 / +341, n 244 / 186 / 35) and gap_breakout / gap_or_retest after 11:00 (small n).
