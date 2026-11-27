# Book search on the prop-account objective — pre-registered 2026-11-03 (before any run)
Founder: "test all" (audit item: "account objective searched directly", "R11 on BOOKS"). Read-only; program research/programs/book_search.py,
output research/programs/out/book_search.txt.

## Account model (unchanged from payout_levers_flex.py, DLL fix included)
Lucid Flex 50K: eval target $3,000, $2,000 end-of-day trail (intraday dip through the floor = breach), 50 % eval consistency, 2-day min,
DLL $1,200 = flatten at −$1,200. Funded: 5 days ≥ $150 since the last payout and cycle profit > 0 → withdraw 50 % of profit (cap $2,000,
min $500), 90/10, floor locks at start + $100 after +$2,100 or the first payout. Budget $361.20 = 4 attempts at $90.30. Horizon 252 sessions.
Trades: edge_lab walk-forward trade files (`*__full.wf_trades.csv`), one trade a day per leg (first entry), scaled to today's size by 307/ATR,
$2/pt per MNQ. In a book, the earliest entry of the day wins (one position a day). Calendar = union of all candidate files' dates (common to
every book, so the 63-session clock is the same for all; book M is re-run on it).

## Pool
The 149 RESEARCH-READY setups of data/readiness/all/scorecard.csv (all NQ, all have wf_trades files) + book M's own legs (M_pair = pdm_mom/pdm_gap
at 1R, M_cascade = so_cascade, M_weak = weak_day_long, M_gor075 = hw_gap_or_retest_rr075_s1) so the search can reproduce M.
Caveat stated up front: the pool was chosen by readiness gates that saw 2011-2024, so 2022-24 is not clean for the POOL, only for the book choice.
2025 starts are the cleanest read and are shown separately.

## Search
- Edge kept 50 % (each leg's per-year mean P&L halved, the house shrink) for selection and judging; zero-edge control = edge kept 0 %.
- Eval book: greedy forward selection, up to 5 legs, each at 3 MNQ, funded fixed at M's (gor075 at 2 MNQ). Add the leg with the largest
  training P(first payout ≤ 63 sessions); tie-break lower never-paid (12 months). Stop when the best addition gains < 1.0 point.
- Funded book: then greedy, up to 2 legs at 2 MNQ, eval fixed at the selected eval book; same objective and stop.
- Training = starts every 5th session 2016-01-01 … 2021-09-30, simulation cut at 2021-12-31 (no 2022 trade is seen).
- Test = starts every 5th session 2022-01-01 … 2025-12-31 (2025 starts cross the 2026-03-20 → 09-18 data hole; never-paid for them is read
  over the sessions that exist).

## Pass bar (fixed now)
The selected book "beats M" only if, on test starts at edge kept 50 %, the paired difference in P(≤ 3 mo) is > 0 with its 90 %
block-bootstrap interval (quarters of start date resampled, 2,000 reps) entirely above 0, AND never-paid is not worse beyond its interval,
AND the zero-edge control row of the selected book does not explain the gain (gain at keep 0 % ≥ half of the gain at keep 50 % = the
book's advantage is the lottery shape, not edge → reported as such, not adopted).
Also reported: cost view "today" = gross_pts × 307/ATR − 1.36 pts per contract − 0.5 pt more on stopped trades (stop = gross ≤ −0.95 × stop).
Anything inside the intervals is noise and reported as no difference.

## Results (2026-11-03; out/book_search.txt; book_search.py + prop_book_common.py; 274 training starts, 193 test starts 2022-25, 47 in 2025)
Selected on 2016-21 (edge 50 %): **eval** union_2r + rg_orbx15_gap_narrow_not + M_weak (4th leg +0.7 pt, stopped); **funded** with that eval:
cascade_reentry + hw_pdm_mom_rr1_s1; **funded** with M's eval: cascade_reentry + cascade_gap_agree. Training P(≤ 3 mo): M 15.3 %, searched eval
21.2 %, M eval + searched funded 47.8 % (the funded leg is where the training gain sits).
Test 2022-25, edge kept 50 % (P(≤ 3 mo) / never paid in 12 mo, 90 % quarter-block intervals; Δ vs M paired):
| book | ≤ 3 mo | never | EV/start | Δ≤3mo vs M | Δnever vs M |
|---|---|---|---|---|---|
| M | 32.6 [21.8, 43.7] | 29.5 [17.9, 41.9] | +$652 | | |
| S (both searched) | 39.4 | 53.4 | +$453 | +6.7 [−5.2, +18.0] | **+23.8 [+8.6, +39.6]** |
| searched eval + M funded | 37.8 | 34.2 | +$586 | +5.2 [−4.6, +14.3] | +4.7 [−7.3, +17.7] |
| M eval + searched funded | 42.0 | 43.5 | +$366 | **+9.3 [+2.1, +16.9]** | **+14.0 [+2.6, +26.2]** |
Zero-edge control: M 24.9 / 52.3; S 33.2 / 60.1 (Δ +8.3 — S's speed gain over M is fully reproduced with NO edge = lottery shape);
M eval + searched funded 26.9 / 61.1 (Δ +2.1, so its +9.3 is not lottery). Edge 100 %: no book beats M on speed beyond the interval; S and the
searched funded legs are worse on never-paid (+19 to +38). Today-cost view: same picture (M 32.6 / 29.5; M eval + searched funded +8.3
[+0.5, +16.4] faster, +17.1 [+4.7, +30.1] more never-paid). 2025 starts alone: all intervals straddle 0.
**Verdict: FAIL — no book beats M under the pre-registered bar.** The only real speed gain (cascade_reentry + cascade_gap_agree as the funded
book, +9 points within 3 months) comes with significantly more budgets that never pay (+14) and lower EV (−$286/start) — a faster but
riskier funded phase, rejected. The searched eval legs add nothing outside the noise; the full searched book's gain is the lottery shape.
Caveats: the pool was chosen by readiness gates that saw 2011-24 (2022-24 not clean for the pool); training never-paid is truncated at
2021-12-31 (tie-break weak); greedy at a fixed 3/2 MNQ.
