# Backlog batch 2 — the remaining open items that run from bars (pre-registered 2026-11-22, before the run)

Founder: "do both, run all the open tests too". Items of research/backlog_2026-11-22.md still OPEN after batch 1, except the
raw order-book ones (2026-11-22_box_break_mbo.md). Program research/programs/backlog_batch2.py → out/backlog_batch2.txt.
Data: NQ 1-minute hole-filled cache, RTH; ATR14 = mean of the prior 14 RTH ranges; periods 2010-19 | 2020-24 | 2025-26;
cost 0.25 pt per trade ($5). Trade rules: PASS = mean net > 0 with t ≥ 2 in all three periods. A stop touched in the same
bar as a target counts as the stop.

## B1 (#13, #45) — the paper fleet's 10:00 momentum rule (trend_tod_1000) on 2010-26
At each 1-minute close from 10:00 to 10:29: if |close − close L minutes earlier| ≥ k × ATR(14) of 5-minute bars, enter once
in that direction at the next open. Stop 0.05 × ATR14 (the fleet's 15 points at today's ATR ≈ 307), trail 0.033 × ATR14 behind
the best close, flat 15:55. Grid: k 0.5 / 0.8 / 1.5 × L 15 / 30 × exit trail / 45-minute time stop × both / long / short = 36 cells
(≈ 0.9 by chance at t ≥ 2 in one period; three periods required). (#45: k × the DAY's ATR14 ÷ 12 instead of the 5-minute ATR — 3 more cells, k as above, L 15, trail, both.)

## B2 (#16) — fade at 10:00
|10:00 open − 09:30 open| ≥ 0.25 or 0.50 × ATR14 → enter against it at the 10:00 open, stop 0.25 × ATR14, exit 11:00 or 15:55. 4 cells.

## B3 (#14, #47) — 10:00 data-release days
No 10:00 release calendar is on disk; ISM days are derived: the 1st (manufacturing) and 3rd (services) session of each month.
(a) Break of the 09:55–09:59 range by a 1-minute close between 10:00 and 10:14, enter at the next open, stop the other side of
that range, exit 11:00 — on ISM days; PASS as above on ISM days. (b) The B1 base cell (k 0.8, L 15, trail, both) on ISM days vs
the other days: reported; SPLIT matters only if one side loses in all periods and the other passes.

## B4 (#20, #49, #52) — profile shape
Yesterday's RTH volume profile from 1-minute bars (each bar's volume spread evenly over its range, 30 equal price bins).
Shape by the POC bin: P (top third), b (bottom third), D (middle). "Thin" and "double" shapes are not built.
(i) Markov on shapes: 3×3 transition matrix; PASS = chi-square p < 0.01 in every period and a cell ≥ 30 % off its base rate in all three.
(ii) Yesterday's shape → today's arm F flags (R per flag; FILTER / SIZE HINT rule of batch 1) and today's open→close move (description).
(iii) #49: the B1 base cell with the entry beyond the developing 09:30→entry POC in the trade's direction vs not: reported; the
filter passes only if the kept side passes B1's rule and the dropped side loses in all periods.

## B5 (#33) — the flag rule on other markets
RTY (2017-07 →) and ZN (2010-06 →) 1-minute continuous front contract, ET clock, prices scaled so one tick = 0.25 (RTY × 2.5,
ZN × 16) and replayed by the same binary and config as the NQ list (arm F, abk_flags; its gap side, ≤ 2 a day, the NQ skip-day
lists unchanged). R per flag net of $5 (RTY 0.25, ZN 0.08 scaled points). PASS per market = mean R > 0 with t ≥ 2 in every period
with ≥ 100 flags. GC is not run (the file on disk is sparse: 252k bars for 16 years); CL and 6E are not on disk.

One run. No other cells, thresholds or markets after it.
