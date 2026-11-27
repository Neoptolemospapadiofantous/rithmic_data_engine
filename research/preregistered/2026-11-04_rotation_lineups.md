# 2026-11-04 — A different strategy on each of the 5 accounts (R1 follow-up, at the plan's sizes)

Founder: "lets test 1 but layout the list of how we do it" (1 = R1 of 2026-11-04_lottery_accounts.md). Written before the run. Read-only.
Program `research/programs/rotation_lineups.py` (account model and reads = lottery_accounts.py; plan sizes: evaluation 3 MNQ, funded gap
retest 0.75 R 2 MNQ; MES accounts evaluation 6 MES first of ES cascade / weak-day, funded ES gap retest 4 MES; no caps; accounts a week apart).

Lineups: PLAN 5 × M · L1 pair / cascade / weak / gap retest 2 R (model take) / high-PF pair · L2 M, M, pair, cascade, gap retest ·
L3 M, pair, cascade, gap retest, MES · L4 3 × M + 2 × MES · L5 pair, cascade, weak + 2 × MES.

Decision rule: a lineup replaces the plan if at half edge 2019-24 "none paid" falls by ≥ 5 points with ≤3-month odds within 5 points and
median net ≥ plan − $250, AND it does not lose on those in 2025-26, AND the "none paid" drop is larger than the zero-edge control's drop.

## Results
(appended after the run)
Run 2026-11-04 ~11:35 ET (out/rotation_lineups.txt). Half edge, any paid ≤3 months / none paid / median net:
| lineup | 2019-24 | 2025-26 | zero edge 2019-24 none |
|---|---|---|---|
| PLAN 5 × M | 41 % / 12 % / +$1,864 | 43 % / 10 % / +$1,795 | 46 % |
| L1 five single legs | 30 / 2 / +$1,670 | 48 / 19 / +$920 | 19 |
| L2 M, M, pair, cascade, gap retest | 40 / 2 / +$2,096 | 52 / 10 / +$1,344 | 20 |
| **L3 M, pair, cascade, gap retest, MES** | **46 / 2 / +$2,122** | **52 / 5 / +$1,472** | 18 |
| L4 3 × M + 2 × MES | 50 / 16 / +$2,817 | 43 / 5 / +$2,060 | 40 |
| L5 pair, cascade, weak, 2 × MES | 45 / 5 / +$2,062 | 38 / 24 / +$1,606 | 27 |

**Verdict by the rule: no lineup passes in full.** L3 clears 2019-24 (none 12 → 2 %, ≤3 months +5, median +$258) and 2025-26 speed
and "none" (52 % / 5 %), but its 2025-26 median is $323 below plan and the zero-edge control drops "none" even more (46 → 18 %) — the
gain is diversification (five different trades rarely fail together), not extra edge. Diversification needs no edge to be real, and the
mean and median stay at the plan's level, so L3 is the recommended lineup to DRY-RUN next to the plan; it is not proven better on money.
L4 has the best typical result (median +$2.8k) but more "nobody paid" years in 2019-24 (16 %). Single legs alone (L1) are too slow.
