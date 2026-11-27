# 2026-11-03 — "probability map": per-day conditions → which setups win → take only the best (walk-forward)

Written BEFORE the run. Founder: "test a version where based on parameters we see which probabilities are available to us and only pick
the best". Program `research/programs/probability_map.py`.

## Setups (walk-forward trade files, data/readiness/all/reports/<id>__full.wf_trades.csv)
pdm_mom, pdm_gap, m1_10am_all, gap_or_retest, so_cascade, weak_day_long, eu_close_cont, fc5_gap, cascade_noon, monday_long, strong_open,
orbx15_gap, mom_scan_3_pb, fr_vwd, ib_narrow (15; research-ready and near-miss, all 1 trade a day each). Each trade in today's points at
1 MNQ: gross × 307 / ATR − 1.36 (measured cost) − 0.5 if it exits at its stop. Also shown at the readiness 10:00 model cost (4.43).

## The map (state known at the open, fixed now; 3 × 2 × 3 × 2 = 36 states)
- gap size: |09:30 open − prior RTH close| ÷ ATR in terciles (cut points from 2011-15 only)
- trade agrees with the gap side (yes / no; no-gap counts as no)
- prior RTH day range ÷ ATR: quiet < 0.8 / normal / loud > 1.2
- VIX fell yesterday (yes / no)

## Selector (walk-forward, no look-ahead)
For each setup × state, an expanding-window estimate of expectancy (pts/trade) and win rate from trades BEFORE the current year
(burn-in 2011-15; scored years 2016 → 2026-10), shrunk toward the setup's own overall past mean: est = (n·m_state + k·m_setup)/(n + k),
k = 20. Each day: among the setups that fire that day, take the ONE with the highest estimate, only if its estimate > +2 pts AND its
past state sample n ≥ 15; otherwise stand aside. One trade a day.

## Benchmarks
(a) take every setup's first signal of the day (first by entry time), (b) the best single setup chosen on the same walk-forward rule
(best past PF, re-chosen each year), (c) RANDOM selector: on the days the map trades, pick a random firing setup instead (400 draws) —
the map must beat ≥ 95 % of them; (d) shuffled-state control: the same map with each trade's state shuffled within its year (100 draws).

## Bar (fixed now)
Map PASSES if, over 2016-26 scored years: PF ≥ 1.5 and above both (a) and (b); mean pts/trade beats the random selector ≥ 95 %
and the shuffled-state map ≥ 95 %; positive in 2016-20, 2021-24 and 2025-26; ≥ 15 trades a year. Also reported: PF, win rate, max
drawdown at 1 MNQ, trades/yr — against the founder's PF 2.5 / low-drawdown target.

## Results (appended after the run)
Run 1 (as written, ~09:00 ET; out/probability_map.txt) — FAIL: map PF 1.05, 143 trades/yr, mean +2.80 pts (2016-20 −0.05); it beats the
random selector (98 %) and the shuffled-state map (98 %), so the state DOES carry information, but it trades far worse than (a) the first
signal of every day (PF 1.15, +8.85) and (b) the best single setup re-chosen yearly (PF 2.03, 17/yr, +29.3, maxDD $840 — but 2025-26 −1.6).
The map mostly chose so_cascade / cascade_noon / mom_scan_3_pb in states with thin samples.

## Amendment 1 (written after run 1, before run 2): the map restricted to the best setups
Same map, thresholds and controls, but each year the candidate set is only the TOP 3 setups by past PF (all years before), as (b) uses
the top 1. Bar unchanged. If this beats (b) on PF with ≥ 15 trades/yr and positive in all three periods, it is a candidate.
Run 2 (Amendment 1, top-3 setups by past PF; out/probability_map_top3.txt; the first launch silently ran the unrestricted map because
the TOPN argument was reset after being read — fixed and re-run): FAIL. Map PF 1.16, 24 trades/yr, mean +6.91 (2025-26 −12.19), max DD
$3,032 at 1 MNQ; beats the random selector only 28 % and the shuffled-state map 66 % — inside the best setups, the state map picks no
better than chance.

**Verdict: the "pick the best by today's conditions" idea does not work.** The day-state does carry information across ALL setups (run 1
beats random and shuffled at 98 %), but it only helps to avoid the weak ones; the estimates per state are too noisy (36 states × 15
setups) to choose among the good ones. The simplest selector — trade only the single setup with the best past PF, re-chosen each year —
is the best thing here: PF 2.03, 17 trades/yr, 60 % winners, max DD $840 at 1 MNQ — but it LOST in 2025-26 (−1.6 pts/trade), so it is not
a candidate either. Same conclusion as pf25_search: PF ≈ 2, < $1k drawdown per micro, ~17-18 trades a year, recent years mixed.
