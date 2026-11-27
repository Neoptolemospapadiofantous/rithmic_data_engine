# Does the path into the entry raise the WIN RATE of the current setups? (pre-registered 2026-11-24, before any run)

Founder: "there must be a way with path to give us a better way of increasing our WR".
Already in the ledger: path × direction is the confirmed 10:00 edge (190); path ≥ 0.55 on gap retest passes every gate but is only
1.44 × its complement (189); on the cascade "path does nothing" (189); trend-day filters trade less, do not earn more (847); the 10:00
efficiency grid (1018); win rate by selection — conviction score lifts the 10:00 trade 62 → 70 % (754); a 0.5 R target gives 80 % (642).
NOT run: one graded read of the path INTO THE ENTRY, the same way on all four setups, judged on WIN RATE with R as the guard.

Path = signed efficiency ratio over a window ending the minute before the entry: (last close − first close) × trade side ÷ Σ|1-minute
close changes|. +1 = a straight line with the trade, 0 = chop, negative = the window moved against the trade.
- P1 since the 09:30 open (trades entered 09:45 or later)
- P2 the last 45 minutes (the 10:00 rule's own window)
- P3 the last 15 minutes
Books: HOLD (hold_m1_1000), FLAGS (arm F, flags_filled.csv, cost 0.25 pt), GOR (gap_or_retest), CASC (so_cascade) — hole-filled lists.
Win = R > 0. Thirds: cut points from the book's 2010-19 trades, then fixed. 12 cells.

PASS (a way to raise the win rate): HIGH third − LOW third win rate is at least +5 points in each of 2010-19, 2020-24 and 2025-26
(≥ 20 / 20 / 10 trades per group), the HIGH third's mean R is not below the LOW third's in any period, the 2020-26 win-rate difference
has |z| ≥ 2, and Holm p < 0.05 over the 12 cells. The reverse (LOW better by the same rule) is reported as PASS-REVERSED.
Known in advance: the hold's entry rule already requires P2 ≥ 0.30 and every flag is with the move — a pass there would be a finer
grade of a rule already in use, and the 2026-11-19 grid said a LOOSER efficiency bar (0.20) is what helps the 10:00 trade.
Also printed (description): win rate and mean R by fifth of P1 for each book, all years.

Program research/programs/path_winrate.py → out/path_winrate.txt. One run. No rule changes after the run.

## Result 2026-11-24 (after the run; rules unchanged) — out/path_winrate.txt
**1 of 12 PASS: gap retest × the path of the last 45 minutes (P2).**
GOR P2, HIGH third (path ≥ +0.26 with the trade) vs LOW third (≤ +0.14): win 47 % vs 41 % (2010-19), 60 % vs 42 % (2020-24), 48 % vs 37 %
(2025-26); mean R +0.10 / +0.41 / +0.17 vs −0.02 / +0.01 / −0.09; z +3.63 on 2020-26, Holm p 0.00. The LOW third earns nothing in any
period — a SKIP candidate. This is the same finding as gap_or_retest_eff (row 189: path ≥ 0.55 since the open passed every gate; the
strict-bar survivor, t 4.9), now measured on the 45-minute window and on win rate. A candidate that needs forward trades, not a new edge.
Everything else FAILS:
- Hold: path grades flip (P1 +5 / +9 / −8 points; P2 +12 / −2 / −7) — its rule already demands a straight 45 minutes; more is not better.
- Flags: no path read moves the 14-15 % win rate (P2 2020-24 +7.8 points, the other periods −3.2 / +0.8; z +2.68, Holm 0.08).
- Cascade: P2 +8.0 / +3.6 / +18.0 points, R higher in every period, z +1.97, Holm 0.49 — same direction as gap retest, below the bar.
- Path since the open (P1) and the last 15 minutes (P3): nothing on any book.
By fifths of P1 the gain sits only in the straightest fifth (gap retest 54 % vs 45-46 %; hold 47 % vs 23-37 %; cascade 43 % vs 38-41 %).
