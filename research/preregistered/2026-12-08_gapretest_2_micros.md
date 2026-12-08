# The funded plan with the gap retest at 2 micros — pre-registered 2026-12-08, before this run

Founder 2026-12-08: "test gap retest at 2 micros". Source of the idea: funded_book_search.txt (same day) — in the top 50 books of the
2021-22 starts the gap retest was at 2 micros in all 50. That search FAILED as registered; this is one change read off it, so the
2021-22 starts are NOT evidence here (the idea came from them) and the 2024-25 starts have been looked at once (book ranks only).

A = current plan (flags 1, 10:00 hold 2, cascade 1, weak 1, gap retest 1 MNQ). B = the same with gap retest 2.
Setup as funded_book_search.py (its fast pipeline, validated against prop_pipeline.run_pipeline): Lucid Pro 50K, evaluation flags 2 NQ,
fee $103.20, 12 months per start, 1 tick slippage + $5 a contract, lists(live=True).

Periods: P23 = starts in 2023 (used by neither period of the search); P24 = starts 2024-01-01 → one year before the lists end.

## Judged: B against A. PASS only if ALL hold
1. mean 12-month net higher by ≥ $300 in P23 AND in P24, and the median not lower in either;
2. 10th-percentile net not lower by more than $300 in either period;
3. first cash ≤ 6 months not lower by more than 2 points in either period;
4. mean net higher in both periods at 2 ticks slippage;
5. all starts 2023 → end, paired difference B − A per start, block bootstrap (blocks of 60 consecutive starts, 2,000 draws):
   5th percentile of the mean difference > 0.
Printed, not judged: 2021-22 starts, gap retest at 3 micros, funded accounts lost per start, payouts per start, the gap retest's own
yearly points.

VERDICT: PASS / FAIL. Program research/programs/gapretest_2_micros.py → out/gapretest_2_micros.txt. Read-only; nothing changes the bot.
