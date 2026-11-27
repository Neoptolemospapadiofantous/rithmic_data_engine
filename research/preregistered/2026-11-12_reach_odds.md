# Reach odds — distance, time left, range so far (pre-registered 2026-11-12, before any run)

Founder: "these are the correct questions we should ask. three things: how far away the level is, how much time is left, and how big
today's range is so far. do more tests on this". The 2026-11-10 level-reach model found those three carry all the information but
FAILED calibration (ECE 0.022-0.054 > 0.02 on NQ 2020-26: the volatility regime moved). Program research/programs/reach_tests.py →
out/reach_tests.txt. NQ 1m hole-filled cache; ATR = mean of the last 14 RTH ranges; FIT 2010-19, JUDGE 2020-24, RECENT 2025-26.

R1 A CALIBRATED REACH MODEL. Samples: decision times 10:00, 10:30 … 15:00; blank prices at d ∈ {0.1, 0.2, 0.3, 0.5, 0.75, 1.0} ATR above
and below the decision close; label = touched by the 15:54 bar (any later bar's high / low reaches it). Features (all known at the
decision): log(d / ATR), log(minutes left), range so far / ATR, a HAR forecast of today's full range / ATR (fit on FIT: log range on
the prior day, 5-day and 22-day means), and the forecast's remaining part max(forecast − range so far, 0) / ATR. Logistic regression,
FIT only. Baseline B1 = the 2026-11-10 distance × time lookup (fit on FIT). PASS if ECE ≤ 0.02 in JUDGE AND RECENT and log-loss below B1
in both.
R2 ADAPTIVE FIRST TARGET for the 10:00 scale-out: contract 1's target = the distance where R1 gives P(touch by 15:54) = 0.80 at 10:00,
instead of the fixed 15.25 pts (contract 2, common stop 0.15 ATR, break-even after contract 1, hold to 15:54 unchanged; 2 MNQ, 0.91 pt a
contract). PASS if the adaptive form's $/trade beats the fixed one in FIT, JUDGE and RECENT.
R3 "THE DAY STILL OWES RANGE" — at 11:00, if range so far ≤ 0.5 × the HAR forecast: an OCO bracket of stop entries at ± k from the 11:00
close, k = the distance R1 gives P(touch by 15:54) = 0.5; the first side touched is entered (fill at the level, or the bar open if it
gaps through), stop 2k away (the other side), hold to 15:54; 1 NQ, $5. Control: the same bracket on the days that do NOT owe range.
PASS if owed-day net > 0 with t ≥ 2 in FIT and JUDGE, RECENT > 0, and owed > not-owed in all three periods.
No rule changes after the run.

## Result 2026-11-12 (after the run; rules unchanged) — out/reach_tests.txt
R1 FAIL: the logistic model beats B1 on log-loss (0.4489 vs 0.4536 JUDGE, 0.4290 vs 0.4453 RECENT) but its ECE is 0.039 / 0.024 (> 0.02).
The plain distance × time lookup B1 (distance in ATR) is the CALIBRATED one: ECE 0.005 (JUDGE), 0.020 (RECENT). Usable odds = that table.
R2 FAIL by one bar: adaptive first target (P = 0.80 at 10:00) +$3.8 vs +$4.0 a trade in FIT (targets ~6 pts then), but +$70.4 vs +$47.2
(JUDGE, median target 26.6 pts) and +$62.9 vs +$21.1 (RECENT, 40.2 pts); win rate 60 / 71 / 66 % vs 38 / 81 / 76 %. Reading: the fixed
15.25 pts is small for today's range; a target scaled to the day is a CANDIDATE, not a result.
R3 FAIL: owed-range OCO at 11:00 +$5 (t 0.3) / +$172 (t 1.5) / +$538 (t 1.1); not-owed +$25 / +$110 / +$12.
