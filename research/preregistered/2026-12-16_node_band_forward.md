# Forward record: high-volume-node fade and London VWAP-band short (pre-registered 2026-12-16, before any forward data was read)

Founder 2026-12-16: "add the london short and hvn fade to the forward record".
Both are hindsight leads from failed tests of 2026-12-15 (vp_nodes_scalp_ticks FAIL 0 of 72; band_absorption_night FAIL 0 of 48).
Nothing here changes a bot, a config or a rule. A PASS is a candidate for a dry comparison, never a go-live.

## What is recorded
`research/programs/node_band_forward.py`, nightly (`node-band-forward.timer`, Tue–Sat 01:40 ET, after the trade-list refresh), with the
SAME functions as the two backtests (their source is executed, not re-typed). Bars: the refreshed NQ cache (`edge_lab_live/cache/NQ.csv`).
Ticks: the collector's Postgres `ticks` (NQ, price, size, aggressor side), read-only. Cost $5 = 0.25 pt.
Each session is computed once and never recomputed → `data/node_band_forward/{hvn.csv,london.csv,done.json,report.md}`.

A. **HVN fade** — sessions from 2026-12-16. Yesterday's RTH profile, the high-volume node nearest yesterday's close, first touch by
   11:00 ET after price was 0.05 ATR away, limit at the level, flat 11:39:30. All six brackets (target 10 / 15 / 20, stop 1× or 2×) are
   written; the random level (PLACEBO, same code and seed rule) is written beside it.
   PRIMARY = target 15 / stop 30 (the best backtest cell: 64 trades, +5.08 pts, PF 1.79, t 2.2).
B. **London band short** — nights ending from 2026-12-17. 18:00-anchored VWAP + 2.5 SD touched 03:00–07:30 ET, confirmation candle within
   5 bars, entry at the first print after it, stop one tick above the extreme, flat 08:00 ET.
   PRIMARY = SHORT, aggressor buy volume within 2 pts of the high ≥ 2.0 × sell volume and ≥ 20 contracts, target 2 R
   (backtest: shorts +0.225 R against longs +0.002 R in the 338-trade cell; the short split was chosen after seeing the result).
   Also written: every confirmed short and long with both targets and the two volumes, so ratio ≥ 1.5 / 1 R can be read.

## Judged once, on 2027-12-16
A. PASS if ≥ 15 primary trades, mean points after cost > 0, and above the PLACEBO fade 15 / 30 mean with one-sided Welch p < 0.10.
B. PASS if ≥ 30 primary trades, mean R after cost > 0, and above the other confirmed London + 2.5 SD shorts (2 R) with one-sided Welch p < 0.10.
Fewer trades than the minimum: stays open one more year. Otherwise CLOSED.

## Side look (reported once, not counted, not judged)
The collector has NQ ticks from 2026-09-21; the backtests ended 2026-03. `--backfill` runs the same code over sessions before the
start dates into `data/node_band_forward/backfill/`. It is unseen data on fixed rules, but a different tick source and about 40 sessions
(the bar cache has a hole to 2026-09-18 and the profile needs 14 sessions).

## Limits
Collector ticks, not Databento MBO trades (print sizes may be grouped differently). HVN fade ≈ 20 trades a year. A night with a feed gap
(under 5,000 ticks, or not covering 18:30 → 09:00) is skipped and listed. Roll weeks: a first print more than 0.5 ATR from the bar open skips the day.
