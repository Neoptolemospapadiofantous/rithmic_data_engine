# Thin and double-distribution NY profiles on the current setups (pre-registered 2026-11-24, before any run)

Founder: "how profile distribution is the one we want for our set ups" → "for NY" → "ofc" (test the two shapes never defined:
backlog #20 closed P / b / D only and left "thin / double shapes not defined").

## Profile
NY session 09:30-15:59 (or 09:30 → the minute before the entry), NQ 1-minute bars from the hole-filled cache. Each bar's volume is
spread evenly over the price bins its low-high range touches; 30 equal bins between the window's low and high.
- WIDTH = value-area width ÷ range: the value area grows from the busiest bin, adding the larger neighbouring bin, until it holds
  70 % of the volume. High WIDTH = THIN (volume spread along the range, trend-like); low WIDTH = FAT (volume piled in one place).
- DOUBLE = yes when the 3-bin smoothed profile has two peaks at least 8 bins apart, each ≥ 60 % of the highest smoothed bin, with a
  bin between them ≤ 50 % of the smaller peak.

## Reads (16 cells = 4 reads × 4 books)
Known before the open — YESTERDAY's full NY profile:
- A1 yesterday WIDTH (terciles; cut points from the book's 2010-19 trades, then fixed)
- A2 yesterday DOUBLE (yes / no)
Known at the entry — TODAY's developing NY profile, 09:30 → the minute before the entry, only trades entered at 10:00 or later:
- B1 developing WIDTH (terciles, same rule)
- B2 developing DOUBLE (yes / no)
Books (all trades, R per trade): HOLD (hold_m1_1000 walk-forward trades), FLAGS (arm F, inputs_20261122/flags_filled.csv, cost 0.25 pt),
GOR (gap_or_retest), CASC (so_cascade) — the same files as 2026-11-24_gap_build.md.

## Pass rule (either direction may pass)
Difference = HIGH − LOW third, or YES − NO, in mean R. PASS if it has the same sign in 2010-19, 2020-24 and 2025-26 with at least
20 / 20 / 10 trades in each compared group, Welch |t| ≥ 2 on 2020-26, and Holm p < 0.05 over the 16 cells. Fewer trades = "too few" = FAIL.
A PASS is a sizing / skip CANDIDATE that needs forward trades.
Known overlap, stated before the run: a THIN developing profile at the entry is close to the "straight path" read the hold, the gap
retest and the cascade already use; a B1 pass on those books must be read as that rule again unless it also passes on the flags.

## Description (no verdict)
NY days by yesterday's shape (THIN third, FAT third, DOUBLE) and by the 09:30-09:59 shape: today's range ÷ ATR14, |close − open| ÷ range
(how one-way the day was), share of days of each shape per period.

Program research/programs/profile_thin_double.py → out/profile_thin_double.txt. One run (SMOKE=1 prints shape frequencies only).
No rule changes after the run.

## Result 2026-11-24 (after the run; rules unchanged) — out/profile_thin_double.txt
**0 of 16 cells PASS.** Shapes are stable: about 1 NY day in 5 is a DOUBLE (22 / 21 / 19 %), full-day WIDTH thirds 0.47 / 0.57.
- Yesterday THIN vs FAT (A1): flags are a little better after a FAT day in all three periods (thin − fat −0.17 / −0.15 / −0.30 R) but
  t −0.71. Cascade: thin better since 2020 (+0.26 / +0.44 R, t +2.95, Holm 0.05) but the reverse in 2010-19 (−0.10) → sign flips, FAIL.
  Hold and gap retest flip.
- Yesterday DOUBLE (A2): hold and gap retest are worse after a double day in all three periods (hold −0.69 / −0.02 / −0.79 R,
  gap retest −0.08 / −0.05 / −0.53) but t −0.78 / −1.00; flags and cascade flip.
- Developing profile at the entry (B1, B2): nothing on any book. A thin developing profile is NOT better for the hold (0.00 / −0.28 /
  −1.26 R) or the flags; the expected overlap with "straight path" did not show up as a gain.
Description: yesterday's shape says nothing about today — range 1.01-1.06 × ATR and one-way share 0.46-0.50 after FAT, THIN and DOUBLE
days alike. A thin or double first half hour goes with a slightly bigger day (range 1.05-1.11 vs 1.00) and no more one-way.
Nothing to build. With P / b / D (backlog batch 2), profile levels (904, 813) and the overnight profile (gap_build), every NY volume-profile
shape and level read is now closed for the current setups.
