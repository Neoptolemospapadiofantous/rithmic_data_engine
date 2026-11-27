# 2026-11-04 — NY wick flags on ES: the second-market check (readiness gate R6)

Founder: "do all" (after the proposal to check the frozen wick-flag rule on ES). Written before the run. Read-only, build-exp only.
Programs: `research/programs/wick_flag_parity.cpp` and `wick_flag_controls.cpp` with `MKT=ES` (default NQ, unchanged).

## What runs
The SAME bot code and settings as the NQ dry runs (TrendStrategy mode `wick_flag`, 1-5 min charts, wick candles 09:45-10:59 ET,
measured-move target, stop past the wick, same-bar stop first, flat 15:55), one chart at a time, on the ES 1-min edge_lab cache
2010-07 → cache end, every RTH session. Nothing about the rule changes for ES (all thresholds are relative: pole ≥ 4 × average bar,
pullback %, wick %). The ES rule has never been run before this (older flag versions were checked on ES; this one was not).

## Cost and scale
Points scaled to today's ES ATR (57) by prior-14-session RTH range (the NQ run uses edge_lab's ATR, built the same way), then a
round-trip cost of 0.5 pts (+0.25 on a stop exit), reported in $ at 6 MES ($5/pt each, ≈ the 3 MNQ arm's dollar risk). Cost stress
+0.25 / +0.5 pts.

## Controls (same as 2026-11-04_wick_flag_controls.md, 400 draws)
Random direction, post-signal timing (a random minute within 60 after the entry, before 15:25), other day (same minute, ATR-scaled).

## Decision rule (all 1-5 m together)
ES passes R6 if: net > 0 per trade in 2010-18 AND 2019-24, t ≥ 2 over 2010-24, and the three controls each ≥ 97.5 %. 2025-26 is
reported separately (it is the period NQ failed). PASS → propose a third dry-run arm on MES (founder's call). FAIL → the flags'
second-market gate fails too; the NQ forward test continues unchanged (it is already pre-registered). ES and NQ move together
(~0.9 daily correlation), so a pass is support, not independent proof.

## Results
(appended after the run)
Run 2026-11-04 ~15:25 ET as written (out/wick_flag_parity_ES.txt, out/wick_flag_engine_trades_ES.csv, out/wick_flag_controls_ES.txt;
the parity file's "matched" column compares against the NQ research list and means nothing on ES).

**All 1-5 m on ES: 4,524 trades, −$4.76 per trade at 6 MES, t −0.77.** 2010-18 −$11.62 (fails "> 0"), 2019-24 +$0.45, 2025-26 +$6.38;
controls direction 96.8 %, post-signal time 74.0 %, other day 95.5 % (all < 97.5 %); 8 of 17 years positive. 1 m −$22.79 (t −3.0);
2-5 m +$5.73 (t 0.7, controls 98.5 / 86.5 / 99.8 %). NQ, same rule and window: +$28.95, t 4.3, controls 99.8-100 %.
Before cost ES is about +$14 per trade (+0.5 ES pts): small and mostly 2019-24. One reason it does worse than NQ: ES's tick is 5×
larger relative to its range (0.25 / 57 vs 0.25 / 307), so the 1-tick-past-the-wick entry and stop and the round-trip cost take a
bigger share of each move.

**Verdict: FAIL.** The flags fail the second-market gate as well as the 2025-26 holdout. No MES arm. The NQ forward test continues
unchanged (pre-registered); this lowers the prior that it will pass.
