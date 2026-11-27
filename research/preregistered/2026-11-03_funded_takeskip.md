# 2026-11-03 — Is the take/skip model worth building into the funded gap retest? (E2, before the build)

Founder: "more research and then build". Written before the run. Read-only. Program `research/programs/funded_takeskip.py`
(fast_ideas2.py simulator, DLL-fixed, half edge + zero-edge control).

## Question
The multi executor's funded leg = gap retest 0.75 R, stop 0.35 ATR (config `lf_stop_atr` 0.35 — the stop half of E2 is already in the
config), NO take/skip model (multi refuses `ts_model`). The live take/skip model (`gap_or_retest__full__meta_live`, walk-forward, live
features) was fitted on the 2 R version of the same entry. Does skipping its "skip" days improve the 0.75 R funded leg enough to justify
the code change?

## Reads (fixed now)
1. Trade level: hw_gap_or_retest_rr075_s1 trades on model-TAKE days vs SKIP days — mean $ per MNQ, PF, n, per period 2011-18 / 2019-24 /
   2025-26. Only days where the model made a decision count.
2. Account level: Lucid Flex 50K, eval book M (3 MNQ), funded G2 (2 MNQ) vs G2T (2 MNQ, take days only) vs G2T3 (3 MNQ on take days —
   the same risk budget spent on fewer trades). 2019-24 and 2025-26, half edge and zero edge.

## Decision rule
BUILD the model into multi if G2T (or G2T3) improves ≤ 3-month first payout by ≥ 5 points AND lowers never-paid, at half edge in 2019-24,
and does not lose in 2025-26 by more than 5 points; and SKIP days have mean ≤ 0 on the trade level in at least 2 of 3 periods.
Otherwise keep the funded leg as researched (no model) and the build is only E1 + checks.

## Results
(appended after the run)
Run 2026-11-03 ~15:16 ET as written (out/funded_takeskip.txt). Model decisions cover 2015-01 → 2026-03-05, the same span as the 0.75 R
trade file, so every funded trade has a decision (checked: 132 of 132 from 2025 on).

**Trade level ($ per MNQ, full edge):** TAKE / SKIP days — 2015-18 +8.8 (n 137) / −0.7 (n 78); 2019-24 +26.2 (452) / −18.6 (174);
2025-26 +9.3 (112) / **+12.9 (20)**. SKIP ≤ 0 in 2 of 3 periods: the trade-level half of the rule passes, but the model's skips stopped
helping in 2025-26 (only 20 skips, and they made money).

**Account level (Lucid Flex 50K, book M eval; ≤2 / ≤3 / ≤6 months %, never paid %, net $ per account per year):**
| funded leg | 2019-24 half edge | 2025-26 half edge | 2019-24 zero edge |
|---|---|---|---|
| G2 as built (no model) | 16/35/59, never 31, +$627 | 38/47/76, never 24, +$579 | 8/19/31, never 63 |
| G2T model, 2 MNQ | 15/34/58, never 31, +$726 | 35/44/50, never **50**, +$102 | 6/17/42, never 55 |
| G2T3 model, 3 MNQ | 24/45/62, never **38**, +$731 | 38/56/56, never **44**, +$268 | 16/30/46, never 53 |

**Verdict: DO NOT BUILD the model into multi.** G2T3 gains 10 points within 3 months in 2019-24, but never-paid rises 31 → 38 %, and in
2025-26 never-paid doubles (24 → 44-50 %). The zero-edge control shows most of G2T3's speed is the bigger size, not the filter. The
funded leg stays as researched and as configured: gap retest 0.75 R, stop 0.35 ATR, no model. E2 is closed (stop fixed in config; model
not wanted). The earlier "+5.9 vs +15.2 pts" figure compared the 2 R model leg, not this 0.75 R leg.
