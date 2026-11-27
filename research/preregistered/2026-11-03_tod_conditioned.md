# 2026-11-03 — time-of-day entry × exit grid CONDITIONED on the pre-open state (founder: "test all", item 6; audit item 5)

Written BEFORE the run. Extends research/programs/time_of_day_grid.py (unconditional, 2,070 cells, bar t ≈ 3.9; only the overnight
long 18:00 → 07:30 cleared it). Program research/programs/tod_conditioned.py, output research/programs/out/tod_conditioned.md. Read-only.

Data: data/edge_lab/cache/NQ.csv 1-minute (epochs are ET wall clock, no time-zone conversion). Trading day 18:00 → 16:59 (bars from
18:00 belong to the next date, the 17:00 hour dropped), days from 2011-01-01. Price at a grid minute = that minute bar's open (missing
minute → the day is skipped for that cell). Grid: every :00 / :30 from 18:00 to 16:30 (46 points), exit after entry, same day.
Scaling: points × 307 / ATR_d, ATR_d = mean of the prior 14 ok-day RTH (09:30-16:00) high-low ranges (bars.hpp rules).

States, all fixed now:
- **V** = prior VIX change sign: last VIX close strictly before the trading date vs the close before it (data/regime/VIX_History.csv);
  up = > 0, down = ≤ 0. Known at the prior close.
- **W** = weak prior close: prior ok day's RTH close in the bottom 30 % of its RTH range (IBS ≤ 0.30). Known at the prior close.
- **G** = gap sign: today's 09:30 open vs the prior ok day's RTH close (last bar before 16:00); up > 0, down ≤ 0. Known only at 09:30;
  undefined in the roll window (roll −3 … +6 days, bars.hpp) → those days are left out of block A.
- **Block A** (8 states G × V × W): entries 09:30 … 16:00 only (no look-ahead on the gap), exits to 16:30 → 105 entry/exit pairs.
- **Block B** (4 states V × W): entries 18:00 … 09:00 (gap not yet known), exits any later grid point to 16:30 → 930 pairs.
- Both sides (long, short). Total cells M = 8·105·2 + 4·930·2 = 9,120 (a cell needs ≥ 100 trades in 2011-24).

Costs: MAIN 1.36 pts per MNQ round trip at today's size. v2 VIEW: 0.91 + 0.45 + k × 307 (k 0.010 for a 10:00 entry, else 0.002;
no stops in this grid) = 1.97 pts, 4.43 at 10:00.

Luck bar: one-sided Bonferroni over ALL M cells at 5 %: t ≥ Φ⁻¹(1 − 0.05 / M) ≈ 4.40, t of the per-trade net (main cost) over 2011-2024.
2025-26 is never used for the bar. A conditioned cell counts as NEW evidence only if it (1) clears the bar, (2) its 2011-24 mean
exceeds the UNCONDITIONAL mean of the same entry/exit/side by > 2 SE of the difference (else it is the known unconditional effect,
e.g. the overnight drift, re-found), and (3) 2025-26 mean > 0.

Out of sample per state: choose the best cell (highest t, main cost) on 2011-19 within each state; report its 2020-24 and 2025-26 mean
and t, next to the same cell unconditioned. Null expectation: a chosen cell's OOS mean ≈ 0 and positive in about half the states.
Report plainly if nothing passes.

## Results (2026-11-03; research/programs/out/tod_conditioned.md) — NOTHING PASSES
- 3,884 days 2011-01 → 2026-10; 11 of 12 states usable (gap dn · VIX dn · weak has 95 days 2011-24, no cell reaches 100 trades).
  M = 8,910 cells → bar t ≥ 4.39. **0 cells clear it** (main cost); 0 NEW evidence. Block A alone (RTH entries, 1,470 cells, bar 3.98): 0.
- Best cell overall: VIX up · weak prior close, LONG 18:30 → 16:30, +45.0 pts/trade at today's size, t 4.02 (n 604), v2 cost t 3.97,
  2.3 SE above its own unconditional cell; 2025-26 +81 pts (t 1.7, n 55). The top 15 are ALL this state, long, overnight-in — i.e. the known
  weakness × VIX long (ledger S1) plus the overnight drift, re-found; it does not clear the bar and is a multi-hour hold with no stop.
- Best cell per state chosen on 2011-19: positive in 2020-24 in 7/11 states, in 2025-26 in 3/11 — what selection noise looks like.
  No RTH (gap-conditioned) cell is anywhere near the bar; the best RTH in-sample pick (gap up · VIX up · weak, long 10:00→16:30, t 3.47)
  falls to t 0.53 in 2020-24.
