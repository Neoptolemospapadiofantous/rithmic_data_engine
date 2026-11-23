# Energy / compression / session reads on the two hand trades (pre-registered 2026-11-24, before any run)

Founder: "check to see what we tested, if we need to retest or update ideas. and yes do all" — after reading the cloud session
"Candle trading strategies" (22 ideas from the "each session is a plug, levels are resistors" picture; its top five: energy budget,
compression, overnight sweep-and-fail, NQ vs ES, time stop).

## What the ledger already holds (research/README.md row numbers; read the row before relying on it)
| # | Idea | Status |
|---|---|---|
| 1 | Overnight range used up | flags: 347, 377, 909 (flips with the definition — unproven). Hold: only inside the 36-feature model (1000). → E2 here |
| 2 | London–NY agreement | cascade 155; flags + ORB 15: 377 (below the bar); London path 196. Hold: not run → E6 here |
| 3 | First 5-minute candle | 154, 156-158, 182, 234, 357 — closed |
| 4 | Edge by time of day | 311, 333, 410, 698 — closed |
| 5 | 10:00 release days | 576, backlog batch 2 B3 (1057), hold_gates G3 (998) — closed |
| 6 | Afternoon resumes the morning | 217, 258, 480, 993 C — closed |
| 7 | Narrow prior day / NR7 | cascade 207; web rounds 630-635. Hold and flags: not run → E3a / E3b here, D1 |
| 8 | Tight overnight range | cascade 207; flags 909. Hold: not run → E2 here (low third), D1 |
| 9 | Small opening range | flags 909 (quiet open); IB width 763. Hold: not run → E1 here, D1 |
| 10 | Gap-fill odds by time | 258 (gap fills), 639 — a by-time table was never printed → D2 here (description) |
| 11 | Gap vs where yesterday closed | flags 909 (prior IBS against the gap); hold inside 1000 — closed |
| 12 | Half-gap holds | flags 909 (≈ never applies) — closed |
| 13 | Touch count | 262 (73–84 % of level breaks come back), 371, 494 — closed |
| 14 | Overnight sweep and fail | 610: 36 variants, nothing passes; 258 — closed |
| 15 | Thin zones between levels | 790 (LVN traverse), 813 — closed |
| 16 | Odds of reaching the next level | 372, 1007 (distance × time-left table is the usable map) — closed |
| 17 | NQ vs ES | 220, 936; 2026-10-28 new families (the one PASS = the 10:00 momentum family filtered); hold inside 1000. Single read on the hold and flags: not run → E7 here |
| 18 | Volatility regime | hold_gates G1 (998), 933, 961, 965 — closed |
| 19 | Calendar | hold_gates G3 (998), 176, 235, 755, 1021 — closed |
| 20 | Time stop | hold: `stall` exit (< 0.5 R after 60 min) +17.74 vs +18.45, FAIL (997); flags 876, 468, 902 — closed |
| 21 | Partial + runner | hold partial FAIL (997); flags 354, 375; scale-out with ATR target PASS (2026-11-12) — closed |
| 22 | Re-entry after a stop | 140, 271, 354 — closed |

So one batch is owed: the "energy" reads as SINGLE pre-fixed splits on the two hand trades, plus two descriptions.

## Trades
HOLD = the 10:00 momentum hold, edge_lab walk-forward trades (out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv, 468),
R = net_pts / stop_pts, side = dir, entry 10:00. Periods FIT 2011-19 | JUDGE 2020-24 | RECENT 2025-26.
FLAGS = arm F, programs/inputs_20261122/flags_filled.csv (3,178), R = (pts − 0.25) / |entry − stop|. Periods 2010-19 | 2020-24 | 2025-26.
Bars: the hole-filled NQ / ES 1-minute caches (ET wall-clock epochs). ATR14 = mean of the 14 prior RTH ranges.
Every read uses bars that closed BEFORE the entry minute.

## Reads (12 cells)
Tercile reads — cut points = the 1/3 and 2/3 quantiles of the read over that book's FIT-period trades, then fixed:
- E1 range used, RTH: (high − low from 09:30 to the entry) / ATR14. HOLD (= the 09:30-09:59 range), FLAGS.
- E1b range used, whole day: (high − low from the prior 18:00 to the entry) / ATR14. HOLD, FLAGS.
- E2 overnight range: (high − low, prior 18:00 → 09:29) / ATR14. HOLD only (flags: rows 347, 377, 909).
- E3a prior-day range: yesterday's RTH range / ATR14. HOLD, FLAGS.
Yes / no reads:
- E3b NR7: yesterday's RTH range is the smallest of the last 7. HOLD, FLAGS.
- E6 London agrees: sign(close 07:59 − close 02:59) = the trade's side. HOLD only (flags: row 377).
- E7 NQ leads ES: (NQ return − ES return over the 30 minutes before the entry) × side > 0. HOLD, FLAGS.

## Pass rule (per cell; either direction may pass)
Difference = HIGH third − LOW third (or YES − NO) in mean R. A cell PASSES if (1) the difference has the same sign in all three
periods, with at least 20 trades in each compared group in the first two periods and 10 in 2025-26; (2) Welch |t| ≥ 2 on 2020-26
pooled; (3) Holm-adjusted p < 0.05 over the 12 cells (two-sided normal p of that t). A PASS is a sizing / skip CANDIDATE that
still needs forward trades — never a rule by itself. Anything else: FAIL / read only.

## Descriptions (no verdict)
- D1 does compression release? NQ RTH days 2010-26: today's range / ATR14 and the 10:00-16:00 range / ATR14 on all days vs after
  NR7, after a low-third prior range, after a low-third overnight range, after a low-third 09:30-09:59 range (thirds from 2010-19).
- D2 gap-fill odds by time: |gap| ≥ 0.10 ATR14 (09:30 open vs the prior RTH close), buckets 0.10-0.25 / 0.25-0.50 / > 0.50 ATR:
  share filled by 10:00, 12:00, 16:00, and the share filled by 16:00 among gaps still open at 10:00 and at 12:00.

Program research/programs/energy_battery.py → out/energy_battery.txt. One run. No rule changes after the run.

## Result 2026-11-24 (after the run; rules unchanged) — out/energy_battery.txt
**0 of 12 cells PASS.** HOLD 468 trades (+0.110 / +0.762 / +0.621 R), FLAGS 3,064 (+0.368 / +0.463 / +0.533 R).
- Energy budget (E1, E1b): no consistent sign on either trade. "More range used" was BETTER in 2010-24 and worse in 2025-26
  (hold E1 Δ +0.01 / +0.57 / −1.13 R; flags E1 +0.50 / +0.20 / −0.58) — the "little room left" idea is not in the data.
- Overnight range (E2, hold): same sign in all periods (bigger overnight = slightly better, +0.16 / +0.34 / +0.02 R) but t 0.67.
- Compression (E3a, E3b): prior-day range flips on the hold (−0.60 / +1.13 / +0.56; t +2.55 on 2020-26, Holm 0.13). After an NR7 day
  the flags are WORSE in all three periods (−0.41 / −0.26 / −0.47 R, t −1.12) and the hold is worse since 2020 (t −1.99) — the
  opposite of "compression stores energy".
- London agrees (E6, hold): the nearest miss — +0.16 / +0.74 / +0.49 R, same sign in all periods, t +2.28, Holm p 0.25. Same direction
  as the session hand-off row (London with the gap helped ORB 15, below the bar). Read only; not a rule.
- NQ leads ES (E7): on the hold it is the side rule again (YES on 455 of 468 trades — no test possible). On the flags +0.07 / +0.35 /
  +0.32 R, same sign, t +1.25 — read only.
D1: compression does NOT release. After NR7 / a low-third prior range / a low-third overnight range / a low-third first half hour the
day's range is 0.81-0.93 × ATR against 1.03 on all days, in every period; after a high-third overnight or first half hour it is
1.18-1.30. Quiet follows quiet (volatility clusters) — the reverse of the "stored energy" picture.
D2: gap fills by size, stable across periods: 0.10-0.25 ATR gaps fill 72-79 % by 16:00 (51-56 % by 10:00); 0.25-0.50 ATR 52-58 %;
> 0.50 ATR 28-30 % (3-4 % by 10:00). A gap still open at 12:00 fills by the close only 12-20 % of the time, whatever its size.
Nothing to build. The 22-idea list is closed; London agreement and NQ-over-ES on flags stay notes on the chart, not switches.
