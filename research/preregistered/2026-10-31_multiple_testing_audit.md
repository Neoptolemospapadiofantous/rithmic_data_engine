# 2026-10-31 — Multiple-testing audit: how many tests, and which passes clear the luck bar

Program `research/programs/multiple_testing.py` → `research/programs/out/multiple_testing.txt` (read-only on all inputs).
This is an audit of results already on file, not a new test, so nothing below was pre-registered before a run. The method was
fixed before the corrections were computed.

## Method

1. **Count the tests (M).** Sources: edge_lab reports (`data/edge_lab/reports/*.json`, same rows as Postgres `research_ideas`:
   468 ideas, 10,296 screen variants, 834 runs), grid sizes quoted in `research/README.md` and `research/preregistered/*.md`
   (29 distinct grids, 214,227 configurations, deduplicated by size; "candidates" means trades and is excluded), the tally
   in memory `project_prop_account_math.md` (~1,240 setups by 2026-10-13), `research/catalogue/README.md` (218 ledger tests,
   172 pre-edge_lab studies, 66 desk variants), and the paper fleet in CLAUDE.md (4,818 + 948 + 12,031 staged combos).
   Three estimates:
   - **low 1,000**: one test per study or idea. Each idea's own grid is treated as paid inside it (walk-forward re-selection,
     or best-of-N already reported).
   - **central 10,000**: about 3 effective variants per edge_lab idea (~1,400), plus the ~1,240 setups, plus ~1,500 effective
     fleet bases, plus ~45 one-off grids at ~130 effective cells each (~6,000). Neighbouring parameters are strongly correlated.
   - **high 350,000**: every configuration counted as independent. This is an upper bound, not a realistic effective M.
2. **Luck bar.** The expected maximum |t| of M null tests is about √(2 ln M): **3.72 / 4.29 / 5.05**. The one-sided Bonferroni
   5 % critical t is **3.89 / 4.42 / 5.13**.
3. **t-stats.** For the readiness setups, the t comes from walk-forward out-of-sample 2011-24 trades
   (`data/readiness/reports/*__full.wf_trades.csv`). It uses exactly the scorecard's statistic (z = net/ATR, t = mean/sd·√n)
   and reproduces every scorecard t to two decimals. The holdout t uses the same statistic on 2025-01 → 2026-10-23.
   - The path × direction picks take their t from `2026-10-18_path_direction_map.md` (2019-24 confirmation). Their holdout t is an
     **estimate**: the reported +18.4 / +46.2 pts per trade, divided by the 2019-24 per-trade sd and scaled by the ATR ratio between
     the periods (1.60).
   - The VWAP book has **no valid trade file**. `out/ny_e2e.txt` predates the 3× cap-bug fix. Its t (~1.9) is a rough estimate:
     the corrected +3.9 pts/session (CHANGES.md 2026-10-30) divided by the pre-fix daily sd.
4. **Corrections.** All tests are one-sided.
   - Bonferroni and Holm are identical at the top of the list.
   - BH uses q = 10 %. It ranks against the 454 known p-values (every edge_lab OOS t plus these setups), and it assumes the other
     M − 454 are weaker than all of them, which is generous.
5. **Holdout.** A sealed holdout (spec cut at 2024-12 before its first run) is an independent test. It pays only for the number
   of holdout looks taken (21 here), not for M. Seen holdouts get no credit. Two combinations are reported:
   - **Fisher**: the WF p adjusted by M, combined with the holdout p adjusted ×21.
   - **Stouffer**: shown for reference.

Assumptions: normal approximation (n ≥ 44 everywhere); trades are independent within a setup; ATR-normalised P&L.

## Results

**Total tests:** roughly 1,000 to 350,000 by count, with a central effective M of about 10,000.

**edge_lab tail:** 38 ideas have OOS t > 3, where 0.6 would be expected if the ideas were independent nulls. That is evidence
something is real. However, 33 of the 38 fall into three correlated NY-open direction families: cascade 17, gap 10, path ×
direction 6.

| setup | t (source) | Bonf / Holm / BH @ M 10k | holdout | verdict |
|---|---|---|---|---|
| gap_or_retest | 3.93 (WF 11-24) | n / n / Y | sealed: t 0.44 (+0.015 R, n 132) | plausible: family real, spec not confirmed |
| pd_gap_1000 | 4.26 (confirm 19-24) | n / n / Y | sealed*: t ≈ 0.96 (est.) | plausible: just under the luck bar, holdout weak |
| pd_mom_1000 | 3.36 (confirm 19-24) | n / n / n | sealed*: t ≈ 2.45 (est.), adj. p 0.15 | plausible, same bet as pd_gap |
| weak_day_long (VIX) | 1.55 (WF) | n / n / n | seen: t 1.96 | likely luck at the program level |
| monday_long | 1.32 (WF) | n / n / n | sealed: t 2.51, adj. p 0.13 | likely luck (holdout alone ×21 fails) |
| so_cascade | 2.94 (WF) | n / n / n | seen: t 1.22 | likely luck alone; supports the family |
| es_cascade | 2.62 (WF) | n / n / n | seen: t 1.90 | likely luck alone; cross-market support |
| flag5_trend | 3.20 (WF) | n / n / n | sealed: t −0.40 | likely luck |
| bdh_opt | 3.40 (WF) | n / n / n | sealed: t 0.23 | likely luck |
| VWAP book (ny_e2e) | ≈ 1.9 (est.) | n / n / n | none clean | likely luck / unproven; forward paper only |

\* The path-direction holdout is described in its own file as "not perfectly clean", because the related gap retest had been
seen on 2025+.

**Conclusions**

- No single setup survives Bonferroni or Holm at the central M.
- No Fisher combination survives at 5 %.
- At the low M, only gap_or_retest and pd_gap_1000 survive.
- The only defensible claim is at the **family level**: "go with the gap / opening direction on a straight NY open". It is backed by
  the excess of t > 3 ideas, ES replication and direction controls. On roughly 100–300 family-level hypotheses (luck bar
  3.0–3.4), the gap family clears the bar. The individual rules within it are interchangeable, and their 2025-26 holdouts are flat
  to weak. Forward trades (R12) are the only clean test left.
