# 2026-11-03 — follow the half hour before an 08:30 ET release (Kurov, Sancetta, Strasser & Wolfe, JFQA 2019; founder: "test")

Written BEFORE the run. The paper studied E-mini S&P futures over 2008-14 and 30 US releases. Before 12 of them, price drifted in the
direction of the coming surprise. The drift starts ~30 min early and is ~40 % of the total move. Their follow-ups ("Drift Begone",
"The disappearing pre-FOMC drift") say tighter release rules may have removed it, so after-2014 years are the main read.

Data: NQ 1m cache, 2011-01 → 2026-10-16. Signal = close of 08:28 − open of 08:00 (known at 08:29:00). Trade at the open of the
08:29 bar, in the signal's direction, IF |signal| ≥ thr × ATR14 (thr ∈ {0, 0.02, 0.05}). Exit at the open of 08:35 / 09:30 / 10:00.
No stop (risk is the release spike). Results are in today-points (× 307/ATR14). Cost = 1.5 pts per round trip at THAT DAY's price
(honest, × 307/ATR), plus 1 pt more on the 08:35 exit (spread right after the release).

Day sets, all known in advance (no use of the 08:30 bar):
- CLAIMS = every Thursday (initial jobless claims, 08:30 weekly; Thanksgiving/Christmas-week shifts ignored);
- NFP = first Friday of the month (the repo's rule);
- ALL = every other weekday, as the no-release control.
Descriptive only (biased: the spike grows with the surprise): SPIKE = days whose 08:30-08:31 volume > 4× the 08:20-08:29 average.

3 sets × 3 thresholds × 3 exits = 27 reads. Bar: t ≥ 3.0, mean > 0 in 2011-18 and 2019-24, holdout 2025-26 > 0, ≥ 30 trades a year
(CLAIMS) or ≥ 8 (NFP), the set beats the ALL control at the same threshold/exit, and the random-direction control ≥ 95 %. A pass goes
to edge_lab + readiness; it is never traded straight from this program.

## Results (appended after the run)
Run 2026-11-03 as written: 3,781 weekdays, 2011-01 → 2026-10-16. Full table `research/programs/out/prerelease_drift.txt`.

**FAIL — 0 of 27 reads pass. Every CLAIMS and NFP read is NEGATIVE in the fit period (t −0.3 to −10).**
- The move is ≈ 0 or negative even BEFORE cost (gross fit −0.8 to −10.5 pts on claims Thursdays). The 08:00-08:29 direction does not
  carry through the release on NQ.
- Claims Thursdays do no better than ordinary weekdays (−1 to −12 pts vs the ALL control). NFP is −20 to +8, with about 5-11 trades a year.
- Even the biased SPIKE set fails (t −1.3 to −6.3). It is chosen after the fact by the release's volume burst.
- The paper's effect (E-mini S&P, 2008-14, second-by-second, measured into the release) does not survive a tradeable 1-minute NQ version
  with costs. This matches the authors' own follow-ups: the drift weakened once release rules tightened. Closed.
