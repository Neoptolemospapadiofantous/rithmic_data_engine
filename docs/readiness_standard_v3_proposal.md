# Readiness standard v3 — PROPOSAL (2026-11-03, not in force)

Status: a proposal for the founder. v2 (docs/readiness_standard.md) stays in force until the founder approves this. Then it becomes v3 in
that file with today's date, and the scorecard is re-run under BOTH versions so every change of level is visible.

Why: the 2026-11-03 four-lane audit (research/audit_2026-11-03_what_we_miss.md) found that v2 rarely passes a fake edge (a zero-edge rule
passes R2-R9 in 0-1 % of simulated runs) but rejects small real edges. A true +0.10 R edge at 50 trades a year passes about 14 % of the
time. Most of that loss is by design (R9 t ≥ 3, the fixed R2 floor). It also found two leaks and one gate that judges the wrong unit.
Each change below says what it fixes, and whether it makes the standard looser (L) or stricter (S).

| # | change | why | L/S |
|---|---|---|---|
| 1 | **R8 holdout adds a DECAY test:** the holdout mean must not be below the walk-forward mean by more than 2 standard errors of the holdout (one-sided). The existing ≥ 30 trades and net > 0 stay. | Example: gap_or_retest walk-forward +0.147 R, holdout +0.023 R (t 0.3) passes v2. R8 alone passes 70-88 % of zero-edge rules in the audit's simulation. | S |
| 2 | **Holdout leak closed:** every edge_lab gate (R1 screen, R3 controls, R7 robustness incl. "latest era", the plateau) is run on data cut at 2024-12; 2025-01 onward is read ONLY by R8. | R7's "2023-26 positive" and the plateau see the 2025-26 months R8 is meant to judge cleanly. | S |
| 3 | **R2 floor as a confidence bound:** expectancy's 80 % lower bound ≥ 0 AND point estimate ≥ +0.05 R (was point ≥ +0.08 R). n ≥ 150 and PF ≥ 1.15 stay. | A true +0.08 R edge fails the v2 point cut about half the time at any sample size. | L |
| 4 | **R9 by family:** the multiple-testing count is the number of ideas in the setup's FAMILY (the README groups them), with the bar from a Bonferroni-style correction at 5 % (e.g. 30 ideas → t ≥ 3.1, 10 → t ≥ 2.8), floor t 2.5. Setups that pass R1-R8 with t 2.5-3.0 under v2 get a WARN plus R12 at 80 forward trades instead of 40. | t ≥ 3 against all 467 ideas punishes families tested once; the weak-day long (t 1.8 on 761 trades, holdout +0.40 R) can never reach it. | L (offset by the doubled R12) |
| 5 | **R6 (second market) becomes WARN when the setup is declared NQ-specific before its first run** (a flow that exists only in NQ — e.g. Nasdaq rebalances, mega-cap earnings). Otherwise unchanged. | 11 ideas fail on R6 alone; ES also carries a flat 0.35-pt cost in each era's points. | L |
| 6 | **R11 judged on the BOOK as well as the setup:** a setup that fails R11 alone may PASS R11 as a member of a declared book. The book's 95th-percentile one-year drawdown (bootstrap of the book's days, at the book's sizing) ≤ the account's allowance; each member keeps its own R1-R9. | 96 of 149 research-ready setups fail R11 alone; a single setup at about Sharpe 1 cannot fit a $2,000 trail, but a book of partly independent setups can. | L |
| 7 | **One cost everywhere:** edge_lab's walk-forward choice and its era checks charge the v2 today-cost in ATR units (not a flat 1.0 pt in each era's points). Every one-off research program imports the same cost + fill module (research/programs/costs.py, to be written), which also fixes: a gap-through stop fills at the bar open; a missing last bar is never booked as 0. | Era-mixed costs weight the variant choice toward recent years; one-off programs each had their own cost and fill shortcuts. | — |
| 8 | **10:00 latency term to be validated:** the k = 0.010 ATR term for 10:00 entries (≈ 3.1 pts per MNQ at today's size, from an MBO latency replay) is replaced by live-fill evidence once ≥ 30 live/paper 10:00 entries exist. Until then R5 stresses the base cost ×2 and the latency term ×1 (not ×2). | Measured all-in signed live cost is ≈ 1.3 pts per MNQ; doubling an unvalidated 3.1-pt term is what keeps failing 10:00 entries (scalp_m1_1000 stress PF 0.82). | L |
| 9 | **Known-answer checks in ATR units:** the validation suite plants edges of 0.05 / 0.10 / 0.15 R at 50 and 150 trades/yr on real-NQ-shaped synthetic data and reports the pass rate — a POWER table published with every scorecard. | The "≈ 5 pts detection limit" was planted in points on synthetic data and does not translate to today's size. | — |
| 10 | **Account decisions carry confidence intervals:** every payout table (time to first payout, never paid, EV) reports a block-bootstrap 90 % interval by quarter, and a zero-edge control row. Differences smaller than the interval are reported as "no difference". | Overlapping 12-month windows make 2019-24 ≈ 24 independent quarters → ±20 points; "3/2 is best of 9" was inside the noise. | S |

Not changed: R1, R3, R4, R5 (except 8), R10, R12 rules; levels; the rule that a FAIL is never tuned on the data that failed it.

Expected effect (to be measured, not promised): a few setups move up (weak-day long, monday_long, m3_volctl_close may reach WARN-level
research-ready; several books may pass R11), and some current RESEARCH-READY setups may drop on the decay test (gap_or_retest is the
known case). Running v2 and v3 side by side on the full scorecard is the first step after approval.
