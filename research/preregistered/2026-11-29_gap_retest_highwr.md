# High win rate on the gap retest: the same small-target / wide-stop shape (pre-registered 2026-11-29, before any run)

Founder: "what can be done for daily", then "yes run 2" (option 2: the 10:00 high-win-rate shape on the gap retest, the other trade with a
measured direction edge, which trades on different days).

## Why
2026-11-28 (`2026-11-28_m10_atr_highwr.md`): the 10:00 momentum side with target 0.10 ATR / stop 0.30–0.60 ATR PASSED (81–87 % wins, beats a
random side) but only ~37 trades a year. A wide stop and a small target only add up when the side is right more often than chance. The gap
retest (`gap_or_retest`, edge_lab PASS, walk-forward +8.2 pts/trade, beats random direction in 100 % of seeds) is the other side with a
measured edge. Does its side, with the high-win-rate shape, also win 80 %+ and beat its geometry — and how many more days does it cover?

## Rule (the edge_lab `gap_or_retest` scan, re-implemented, frozen)
- Side = sign of the gap: 09:30 open − prior RTH session's last close, |gap| ≥ 0.10 ATR. No gap = no trade.
- Opening range = high / low of 09:30–09:44. First completed 5-minute bar (bars ending 09:50 → 14:00) that, for a long, trades at or below
  the range high and closes above it (short: at or above the range low, closes below it). No retest = no trade. One trade a day.
- Market at the OPEN of the minute after that bar; target T × ATR, stop S × ATR, flat at the 15:54 bar's close (m10_atr_highwr's exit).
- ATR = mean of the last 14 RTH high–low ranges (known before the day), same as the 2026-11-28 test.
- Fills as 2026-11-28 (`m10_validate.trade`, imported): cost 0.25 pt; 1 tick on the entry and on a stop / time exit; a stop gapped through
  fills at the bar's open; target and stop in one 1m bar = stop.
- No trade in the roll window (edge_lab `!rollwin`, src/research/bars.hpp: roll Thursday − 3 … + 6 calendar days; roll Thursday = the
  third Friday of Mar/Jun/Sep/Dec − 8 days).

**Amendment 1 (2026-11-29, before the run):** the first draft left `!rollwin` out; a count-only smoke (no trades scored) gave ~127
 signal days a year against edge_lab's ~110. The roll window is part of the frozen rule, so it is applied.

## Grid — 9 cells
T ∈ {0.10, 0.15, 0.20} × S ∈ {0.30, 0.45, 0.60}.

## Data and periods
NQ 1m, `edge_lab_live/cache/NQ.csv` (the same file as 2026-11-28). FIT 2010-07 → 2019-12, CHECK 2020-01 → 2024-12, SEEN 2025-01 → last
session. **SEEN is not clean** (the gap retest's 2025-26 trades were looked at on 2026-10-31 and 2026-11-27): a requirement, not a holdout.
FORWARD since 2026-11-11 counted and printed only.

## A cell passes when ALL hold (identical to 2026-11-28)
1. ≥ 30 trades in FIT and in CHECK.
2. Win rate ≥ 80 % in FIT and in CHECK.
3. Mean net per trade > 0 in FIT, CHECK and SEEN.
4. Beats its own geometry: random side on the same days and the same T / S (3,000 draws, seed 20261129); one-sided p of the 2010-2024 mean
   net ≤ 0.05 after Holm over the 9 cells.

VERDICT: PASS (cells …) if at least one cell passes, else FAIL. No rule change from this run; a pass earns a forward record, not money.

## Printed without a verdict
Per cell: trades a year, average win / loss in points and ATR, worst losing streak, random-side win %. Coverage: gap-retest days, 10:00
signal days, overlap (and how often the two sides agree), and the union per year. For the cell T0.10 / S0.30 on both trades: the combined
"first signal owns the day" record 2010-2024 (gap retest if its entry is before 10:00 or the 10:00 trade has no signal, else the 10:00
trade): trades a year, win %, mean net — printed only, the combined book is option 3 and needs its own registration. Lucid Pro 50K as
2026-11-28 (`prop_pipeline.run_pipeline`, ~$400 risk at the stop, 1–40 MNQ, starts every 5th session 2020-01 → 2025-11, 12 months).

Program research/programs/gap_retest_highwr.py → out/gap_retest_highwr.txt. One run.
