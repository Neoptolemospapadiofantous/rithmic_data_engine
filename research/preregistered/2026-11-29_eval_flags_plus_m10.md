# Evaluation: flags with the pass exit, plus the 10:00 momentum trade (pre-registered 2026-11-29, before the run)

Founder: "it can be flags and momentum for the eval what do you think" → "yes run the test".
2026-11-29_lucid_eval_pass.md found flags + the 10:00 hold at $600 risk 46 % vs 43 % (+3, below its +5 bar), on closed trade results
and before the pass exit and the wide-stop skip. Not tested: the same addition on the evaluation as it is traded now.

Program research/programs/eval_flags_plus_m10.py → out/eval_flags_plus_m10.txt. Read-only. It executes lucid_eval_pass_exit.py's
replay code unchanged (flag list, minute bars, per-flag stop / target walk) and adds a time-aligned day: every open trade's result is
followed point by point on the 1-minute bars, the day's combined open + closed result is checked at each point.

## Account (the evaluation as traded: target $3,000, $2,000 EOD trail locking at +$100, daily limit $1,200)
Flags: 2 NQ, stop ≤ 30 pts only, costs 0.5 pt + 0.25 pt on a stop. PASS the moment balance + the day's combined result ≥ $3,000
(the pass exit; with two positions open this is the combined result, a small idealisation). The day ends at −$1,200 combined.
10:00 trade: the walk-forward list hold_m1_1000 (entry 10:00, its own stop `stop_pts`, exit at the list's exit time), replayed on the
minute bars from the open of its entry bar; size MNQ = round(risk ÷ (stop_pts × $2)), 1-40; costs 0.75 pt.
PARITY (must hold or the run is INVALID): arm B (flags only) within 2 points of the 2026-11-29 result (54 % MAIN / 53 % RECENT), and
the replayed 10:00 trade's mean points within 1.0 pt of the list's on the trades used.

## Arms (3 verdict looks)
- B     flags only (baseline)
- H600  + the 10:00 trade at $600 risk
- H300  + the 10:00 trade at $300 risk
- HX    + the 10:00 trade at $600 risk, not taken when the day's result is below zero at 10:00

## Pass (each arm vs B)
Pass rate ≥ B + 3 points on MAIN (starts 2021-11-26 → 2025-11-05) AND on RECENT (2025-01-02 → 2026-09-30); median sessions to pass
not more than 5 slower on MAIN. A pass is a candidate for the multi-trade bot build, not a change for the first sessions.
Printed without a verdict: pass rate by start year, share of days the daily limit ended, the 10:00 trade alone. No other sizes or rules.

## Results
### Run 2026-11-29 (out/eval_flags_plus_m10.txt)
**FAIL by the letter, 0 of 3 — a near miss.** Parity held (flags only 53 % MAIN / 53 % RECENT vs 54 / 53; 10:00 replay mean difference −0.99 pt).
Pass rate MAIN / RECENT: B flags only 53 / 53 % · H600 56 / 56 % (+3 / +3, just under the 3.0-point bar before rounding) · H300 56 / 58 % (+3 / +5) ·
HX 56 / 56 %. Median 3 sessions on every arm; days ended by the daily limit 9.5 % → 9.9-10.5 %. By start year the gain is 0 to +8 points and never negative
except 2024 H300 (−1). The 10:00 trade alone since 2021-11: 37 a year, +35.9 pts a trade net, 38 % winners, mean stop 62 pts.
Read: the 10:00 trade adds about 3 points of pass rate on top of the pass exit, at either size; not enough to meet the bar set before the run.
A candidate to include when the multi-trade bot is built (at the smaller $300 risk), not a change for the first sessions.
