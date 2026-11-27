# 2026-11-04 — Controls for the NY wick flags (the edge_lab tests, run on the bot's own trade list)

Founder: "run the edge_lab controls on the NY flags". Written before the run. Read-only.
edge_lab's spec language cannot express this rule (a pole search over 3-15 bars, a flag of 2-12 bars, a stop order valid 2 bars), so
the controls are run on the trade list the bot itself produces: `research/programs/wick_flag_parity.cpp` (TrendStrategy mode
wick_flag, one chart at a time, 1-5 min, both sides, entries 09:45-11:00 ET, measured-move target, stop past the wick, exits
stop-first on the same bar, session end 15:55) → `out/wick_flag_engine_trades.csv` (now with entry price and target distance).
Program `research/programs/wick_flag_controls.cpp`. Cost: points × (307 / that day's ATR) − 1.36 pts, −0.5 more on stop exits; $ at 3 MNQ.

## Tests (each on the pooled 1-5m trades and per chart)
- T1 DIRECTION: same day, entry minute, stop and target distances, the direction flipped at random (400 draws) → % of draws whose
  mean net ≤ the real mean. edge_lab bar: ≥ 97.5 %.
- T2 TIME: same day, direction and distances, entry at the OPEN of a random minute 09:45-10:59 (400 draws) → same %.
- T3 DAY: same entry minute, direction and distances scaled by the ATR ratio, on a random other session 2010-26 (400 draws) → same %.
- T4 ERAS / YEARS: mean net per trade 2010-18, 2019-24, 2025-26; positive years. No parameter is fitted, so the walk-forward = these
  out-of-sample eras; the 2025-26 slice is the holdout (it was seen before — stated, not hidden).
- T5 COST: +1 pt and +2 pts a round trip.
- T6 STRENGTH: t of the mean net per trade (bar 3.0 for a searched family).
Every control simulates exits the same way as the real trades (first touch, stop first inside a bar, 15:55 close).

## Decision
PASS (= research-ready by our standard) if pooled: T1, T2 and T3 ≥ 97.5 %, all three eras > 0, net > 0 at +1 pt, t ≥ 3.
Otherwise the flags stay a dry-run experiment only.

## Results
(appended after the run)

## Amendment (before the second run): T2 as written is LOOK-AHEAD
The first run gave T2 (random minute 09:45-10:59, same day, flag's direction) +$104 per trade against the real +$29 → 0 %. That twin
knows the direction the flag only showed LATER and enters before it (feedback memory: "same-day 09:45-14:00 random twin is look-ahead";
2026-10-20). T2 is replaced by T2' POST-SIGNAL TIME: same day, direction and distances, entry at the open of a random minute from the
flag's entry minute to 60 minutes later (capped at 15:24) — the same information as the flag, only the exact timing differs. T2's
first-run numbers are kept in out/wick_flag_controls.txt as the invalid version.
Run 2026-11-04 ~14:05 ET (out/wick_flag_controls.txt; look-ahead first run kept as out/wick_flag_controls_t2_lookahead.txt).
Pooled 1-5m (4,221 trades, chart by chart): net +$28.95 per trade at 3 MNQ, t 4.32 (overstated: trades on different charts overlap the
same moves; per flag-day with one position at a time it was t 2.7-3.0) · DIRECTION 99.8 % · POST-SIGNAL TIME 99.8 % · OTHER DAY 100 % ·
+1 pt +$22.95, +2 pts +$16.95 · eras 2010-18 +$19.06 (2,231), 2019-24 +$49.66 (1,633), **2025-26 −$4.03 (357)** · 14/17 years positive.
2-5m: all three controls 100 %, t 4.29, but 2025-26 −$18.44 (222). By chart: 1m weak (t 1.2, time 79 %); 2m and 3m pass dir/day but
2025-26 −$22 / −$48; 4m best (+$73, controls 95-100 %) but 2025-26 −$25 (37 trades); 5m fails the controls (dir 30 %, time 5 %).
**Verdict: FAIL the pre-registered rule on the holdout era** — the controls say the flag's direction and exact timing were real in
2010-24 (not luck, not just "a trending day"), but 2025-26 is ≈ 0 to negative. Not research-ready. The dry-run bot stays an experiment
(forward records only); no account money on it.

## Follow-up (founder: "are you sure we don't have to change something?") — diagnostics only, nothing fitted
2025-26 by month is lumpy: 2025 −$12/trade (Feb −$4.7k, Nov −$4.4k, Dec −$1.9k at 3 MNQ; Apr +$7.8k), 2026 to Mar 5 +$21/trade.
Shorts −$8.4, longs −$1.0. Shape vs earlier eras: stop ≈ 0.07 ATR, target ≈ 7.4 R, 82 % stopped in every era — but the target is hit
10 % of the time in 2025-26 vs 13-15 % before. Equal RISK per trade (instead of a fixed 3 MNQ): all 1-5m +0.10R / +0.31R / +0.03R
(t 0.2) by era — still ≈ 0 in 2025-26. Wider-stop flags lost in 2025-26 (−0.20R) but not before (+0.13 / +0.28R), so a stop-size cap
would be fitted to the holdout. One position at a time + green + −$300 (the bot's real day rules): 2025-26 +$27.7 per flag-day over 130
days — positive, but these day rules were also chosen after seeing data. Conclusion: no change is justified by 2010-24 alone; the
2025-26 weakness is fewer measured moves reaching target. The bot runs unchanged as a forward test.
