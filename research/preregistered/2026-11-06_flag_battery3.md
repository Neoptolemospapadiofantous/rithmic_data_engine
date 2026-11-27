# 2026-11-06 — Gap-side wick flags: battery 3 (written before the run)

Founder: "more tests". Read-only; research/programs/flag_battery3.py on the battery-2 replays (out/flag_battery2/base_feat.csv = arm D,
tf12.csv / tf345.csv = the single-chart-group replays), NQ bars, edge_lab ATR. Net R per trade at today's cost (flag_pbo.py formula).
Not possible on our data: other markets (no YM / RTY / GC / CL minute bars); a 10:00 release calendar (releases.csv carries only the
08:30 CPI / PPI / NFP, already tested 2026-11-05). Not in this battery: scale-in and second-chance re-entry (need two-position code).

B1 ATTEMPT CAP — keep only the first N trades of the session (N = 1, 2, 3) vs the base (≤ 5, stop once green). Per-SESSION R.
   PASS: higher than the base per session in BOTH 2019-22 and 2023-26, paired session bootstrap p ≤ 0.005.
B2 WINDOW THIRDS — entries 09:45-09:59 / 10:00-10:29 / 10:30-11:00, R per trade. A third is DROPPED only if its R is ≤ 0 in all three
   eras and it is worse than the other two pooled with p ≤ 0.005 (within-year permutation).
B3 WEEKDAY — Monday, Friday vs Tue-Thu; same rule as B2 (a day is dropped only if ≤ 0 in all three eras and worse, p ≤ 0.005).
B4..B7 FILTERS (kept vs dropped, the battery-2 rule: ≥ +0.15 R in BOTH 2019-22 and 2023-26, same sign in 2010-18, within-year
   permutation p ≤ 0.005, and the dropped trades' total R ≤ 0 in 2019-26):
B4 FAST POLE — pole length in chart bars ≤ its 2010-18 median.
B5 NESTED — 3-5 m trades only: a 1-2 m replay trade the same way whose entry lies inside this flag's pole window (from the feature
   columns: pole start = registration minute − (flag bars + pole bars) × chart minutes); 1-2 m trades are all kept.
B6 GAP NOT HALF FILLED — before the entry, price has retraced less than half of the morning gap (toward the prior close).
B7 SMALL YESTERDAY — yesterday's RTH range ÷ ATR below its 2010-18 median.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_battery3.py → out/flag_battery3.txt; 1,452 base trades). **Nothing passes; nothing dropped.**
B1 cap per session vs base (2019-26): first 1 −0.037 (p 0.94), first 2 −0.006, first 3 ±0 — taking the later flags of the day adds R;
  flag-days carry 1 trade 596×, 2 279×, 3 83×, 4 11×, 5 1×.
B2 thirds, R per trade 2010-18 / 2019-22 / 2023-26: 09:45-09:59 +0.20 / +0.74 / +1.06; 10:00-10:29 +0.22 / +0.23 / +0.11; 10:30-11:00
  +0.37 / +0.40 / +0.15 — all positive in all eras; the first quarter-hour is the best recently (not a rule: 2010-18 is the weakest).
B3 weekday: Monday +0.18 / +1.28 / +0.14, Tue-Thu +0.28 / +0.33 / +0.35, Friday +0.30 / −0.08 / +0.52 — no day is ≤ 0 in all eras.
B4 fast pole −0.10 (p 0.74); B5 nested 1-2 m flag in the pole +0.37 (p 0.18; 2010-18 −0.41 — reversed); B6 gap not half filled −0.14
  (p 0.76); B7 small yesterday +0.10 (p 0.31). Every filter's dropped trades total a positive R.
