# 2026-11-03 — four plan tests (founder: "run all four")

Written BEFORE the run. Program research/programs/plan_tests_20261103.py → out/plan_tests_20261103.txt. Read-only.

Plan model (Lucid Flex 50K, as adopted 2026-11-02): the one-position-a-day book (first leg to fire of weak → gor → pair → eu → flag, legs
as in book_payout_25k.py), eval 4 MNQ/leg, funded 1/leg. Eval: $3,000 target, $2,000 EOD trail, 50 % consistency, 2 days, soft DLL $1,200.
Funded: EOD trail locking at start+100 once closing > +$2,100 or after a payout; payout after 5 days ≥ $150 with a positive cycle,
50 % of profit, min $500, cap $2,000, × 0.9. Four attempts at $90.30, starts every 5th session, 12 months. Groups: 2019-24 starts
(fit, as the plan was chosen) and 2025-26 starts (recent).

T1 — funded day stop (P2) and eval day cap (P1).
 P2: in the funded phase close the day's trade once its open profit reaches the qualifying amount (+$150, +$300) + cost.
     Ambiguous losers (MFE reached the amount but the trade lost) keep the loss = conservative.
 P1: in the eval cap a day at +$1,500 / +$1,200 (stays inside the 50 % consistency rule).
 Bar: adopt only if ≤ 3-month odds rise ≥ 3 points in BOTH groups and budget-lost does not rise.
T2 — cascade_noon and mom_scan_3_pb: wf expectancy in R as written (1.0 pt flat), at 1.5 pt flat (live cost), and with cost in ATR units
 (1.5 × ATR/307 — today's cost relative to the day's range). Readiness R2 needs ≥ 0.08 R and R9 t ≥ 3. A flip under the ATR view alone
 is NOT a pass (that view assumes the gross edge in ATR units is stationary); it makes the setup a candidate for a paper twin only.
T3 — contract-roll days: the Monday and Tuesday after each quarterly expiry Friday (third Friday of Mar/Jun/Sep/Dec). Report the
 gap legs' trades on those days vs the rest, the funded gap retest (hw_gap_or_retest_rr075_s1) R2 with them dropped, and the plan
 with those days removed from the gap legs. Dropping is an approximation of the back-adjusted fix (it cannot add masked real gaps).
T4 — the same plan on Lucid Flex 25K: $1,250 target, $1,000 EOD trail, 50 % consistency, soft DLL $600 (ASSUMED), funded lock once
 closing > +$1,100, 5 days ≥ $100, 50 % of profit, min $500 (ASSUMED), cap $1,000 (ASSUMED), × 0.9, price $60 (ASSUMED);
 eval 1-4 MNQ/leg, funded 1. Bar: beats the 50K plan on ≤ 3-month odds in both groups with no more budget lost.

## Results (appended after the run) — out/plan_tests_20261103.txt
Baseline: the plan on Lucid Flex 50K (fixed eval 4 / funded 1, 4 attempts) paid within 3 months in 46 % of 2019-24 starts and 51 % of
2025-26 starts; nothing within 12 months 12 % / 27 %.

**T1 FAIL.**
- Closing the funded day at +$150 drops the ≤ 3-month odds to 8 % / 17 %. At +$300 it is 36 % / 32 %. Small days build profit too
  slowly for the 50 %-of-profit, $500-minimum payout.
- An eval day cap of +$1,500 gives +2 / 0 points and +$1,200 gives −1 / −2: below the 3-point bar.
- The funded 2/leg reference (no stop) is 52 % / 49 %, with nothing paid 27 % / 44 %. That is the known speed-vs-survival trade.

**T2 NO FLIP — and the audit claim behind it was wrong for the scorecard.** Readiness v2 (readiness.cpp l.52-63) ALREADY scores every
trade at today's cost in ATR units. The flat 1.0 pt is only inside edge_lab's own gates (R1/R7, which both setups pass).
- Scorecard R2: cascade_noon 0.0704, mom_scan_3_pb 0.0712. With my most favourable approximation (1.5 × ATR/307) they are 0.0787 /
  0.0789, still under 0.08.
- At live cost charged at each era's real price, both fall to +0.012 / +0.025 R (t 0.6 / 1.0), and 2010-18 is negative.
- Holdouts are positive (+0.10 / +0.14 R, t 1.5 / 1.7).
- They stay NOT READY. At most they are paper twins.

**T3 REAL, but only for the gap retest's own score.** On the Monday and Tuesday after quarterly expiry, the gap retest earns +2.7 pts per trade
(25 trades) vs +16.7 on the other days, and the 10:00 pair earns +3.0 vs +5.9.
- Dropping those days lifts the funded gap retest (rr075) from 0.0733 to 0.0850 R (t 2.69 → 3.06) at edge_lab's cost. That clears
  the 0.08 bar it missed by 0.0001 on the scorecard.
- The plan's payout odds are unchanged (47 % / 51 %), since there are only ~8 such days a year.
- Fix: the back-adjusted roll / rollwin in bars.hpp plus a rescore, and check that the live gap legs skip the first two sessions on a new contract.

**T4 FAIL.** The plan on Lucid Flex 25K (some rules assumed) is best at eval 2 / funded 1: 40 % / 37 % within 3 months (50K: 46 % / 51 %),
with more paid nothing. Eval 3-4 is faster in 2019-24 only (46 %, 38 %) and much worse in 2025-26. The 50K stays.
