# Combined high-win-rate book: gap retest + 10:00 momentum, first signal owns the day (pre-registered 2026-11-29, before any run)

Founder: "lets do it" (option 1 of the 2026-11-29 "what else can we test" list: the combined book printed, not judged, by
`2026-11-29_gap_retest_highwr.md`).

## Why
The 10:00 trade with target 0.10 ATR / stop 0.30-0.60 ATR passed (81-87 % wins, ~37 trades a year). The gap retest with the same shape
failed (76-78 %, no beat over a random side) but trades ~114 days a year. Together they cover ~134 days a year. Is the combined one-trade-a-
day book a real edge — does its side beat a random side on the same days, entries and targets — and does it make money in every period?

## Seen before the run (stated so the reader can discount it)
`out/gap_retest_highwr.txt` printed this book for ONE cell (T0.10 / S0.30) over 2010-2024 only: 1,906 trades, 77.5 % wins, +1.40 pts/trade,
t 2.50. Its FIT / CHECK split, its SEEN 2025-26 record, its random-side control and the other 8 cells were not computed. The 80 % bar of
the two single-trade tests is NOT used here: the combined record at 77.5 % was already seen, so a bar chosen now would be chosen on it.

## Rule (frozen; both sides imported unchanged)
- Gap-retest signal = `gap_retest_highwr.gap_signal` (side, entry minute). 10:00 signal = `m10_validate.side` (side at the 10:00 close).
- A day with either signal is traded ONCE. The gap retest owns the day when its entry is before 10:00 (entry minute < 30) or the 10:00
  trade has no signal; otherwise the 10:00 trade owns it. (The same rule `gap_retest_highwr` printed.)
- Target T × ATR, stop S × ATR, flat at the 15:54 bar's close; fills `m10_validate.trade` (cost 0.25 pt; 1 tick on entry and on a stop /
  time exit; stop first on a shared bar; a stop gapped through fills at the bar's open). ATR = mean of the last 14 RTH ranges.

## Grid — 9 cells
T ∈ {0.10, 0.15, 0.20} × S ∈ {0.30, 0.45, 0.60}.

## Data and periods
NQ 1m, `edge_lab_live/cache/NQ.csv` (same file as both earlier tests). FIT 2010-07 → 2019-12, CHECK 2020-01 → 2024-12, SEEN 2025-01 → last
session (not clean: both legs' 2025-26 trades were looked at). FORWARD since 2026-11-11 printed only.

## A cell passes when ALL hold
1. ≥ 30 trades in FIT and in CHECK.
2. Mean net per trade > 0 in FIT, CHECK and SEEN.
3. Beats its own geometry: random side on the same days, same entry minute, same T / S (3,000 draws, seed 20261130); one-sided p of the
   2010-2024 mean net ≤ 0.05 after Holm over the 9 cells.
4. The gap-retest-owned days alone also beat their random side (p ≤ 0.05 one-sided, 2010-2024, not Holm-adjusted): the book must not be the
   10:00 edge carried by gap-retest noise.

VERDICT: PASS (cells …) if at least one cell passes, else FAIL. No rule change from this run; a pass earns a forward record, not money.

## Printed without a verdict
Per cell: win % by period and the random side's win %, trades a year, owner split, average win / loss, worst losing run, forward record.
Lucid Pro 50K as the earlier tests (`prop_pipeline.run_pipeline`, ~$400 risk at the stop, 1-40 MNQ, starts every 5th session 2020-01 →
2025-11, 12 months), next to the 10:00 trade alone in the same cell.

Program research/programs/combined_highwr.py → out/combined_highwr.txt. One run.
