# Distance-to-target ("barrier") sizing on book M — pre-registered 2026-11-03 (before any run)
Read-only; program research/programs/barrier_sizing.py, output research/programs/out/barrier_sizing.txt. Account model, trades, calendar,
shrink, train/test split, intervals: exactly as preregistered/2026-11-03_book_search.md. Funded fixed at gor075 2 MNQ. Only EVAL size varies.

## Policies
1. Rule grid: base b ∈ {2,3,4} MNQ; near-target up-size: when profit ≥ $3,000 − T, T ∈ {none, 500, 1000, 1500}, size u ∈ {b+1, b+2};
   near-floor down-size: when room to the trailing floor ≤ R, R ∈ {none, 500, 700, 1000}, size d ∈ {b−1, 1} (≥ 1).
   (Near-floor wins when both apply.) ~150 distinct policies.
2. DP table: backward induction as in research/programs/prop_dp.py, adapted to book M's eval day outcomes (one position a day, 1 MNQ/leg),
   eval size k ∈ 0…6, funded size fixed 2, outcomes = 50 quantile bins of the 2016-21 training days (DLL applied per day before binning),
   63-session horizon, 4 attempts. The table is then run on the ACTUAL day sequences in the same account simulator.
Selection: best training P(≤ 3 mo), tie-break never-paid, at edge kept 50 %. Same for the DP (trained on the same edge-kept-50 % days).

## Pass bar
A policy beats fixed 3 MNQ only if on the 2022-25 test starts the paired P(≤ 3 mo) difference has its 90 % quarter-block-bootstrap interval
above 0 (or, for a "same speed, less ruin" claim: never-paid difference interval below 0 with P(≤ 3 mo) not worse beyond its interval),
and the zero-edge control does not produce the same gain. Also re-run at edge kept 100 % and in the today-cost view.

## Results (2026-11-03; out/barrier_sizing.txt; barrier_sizing.py; same starts as the book search)
126 distinct rules. Best on 2016-21 (edge 50 %): "base 3, 4 within $500 of target, 2 within $500 of floor" (18.2 % vs fixed 3 at 15.3 %, rank 15;
fixed 4 rank 2 at 17.9 %); "same-speed, less ruin" pick: "base 3, 4 within $500 of target". DP table (k 0-6, i.i.d. value 23.6 %): about 3 MNQ
in the middle, 4-6 when behind, 1-2 just before the target; on the actual 2016-21 sequences it does WORSE than fixed 3 (12.4 % / never 78.8 %).
Test 2022-25, edge kept 50 %, Δ vs fixed 3 (32.6 % / never 29.5 %):
- best rule: ≤ 3 mo −2.1 [−4.1, −0.5], never **+14.0 [+4.7, +24.6]**
- same-speed rule: −0.5 [−1.5, 0.0], never **+7.3 [+1.5, +15.1]**
- DP table: **−5.2 [−9.6, −1.0]**, never **+18.7 [+8.9, +28.5]**, EV +$288 vs +$652
- fixed 2: −9.3 [−15.0, −4.2]; fixed 4: −8.3 [−15.5, −1.5], never +21.2.
Zero-edge, edge 100 % and today-cost views: same ordering; nothing beats fixed 3 anywhere outside its interval.
**Verdict: FAIL.** Fixed 3 MNQ is the best eval size for book M; every distance-to-target / distance-to-floor rule and the DP table are
slower and/or ruin more budgets out of sample. The 2026-11-01 prop_dp result ("same speed, half the ruin") does NOT carry over to book M.
Why, plausibly: size-up near the target makes the passing day the biggest day (50 % consistency then blocks the pass) and the DP's
"bold when behind" spends attempts. Not tested on a searched book because none passed the book search.
