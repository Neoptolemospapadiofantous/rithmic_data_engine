# 2026-11-06 — Published flag guidance, tested on the gap-side wick flags (written before the run)

Founder: "check online to see what would improve flags" → "and lets test". Sources (read 2026-11-06): Bulkowski, thepatternsite.com
(Volume.html, HTFStudy.html — stock flags: volume trends down in the flag in 74 % of upward breakouts; falling-then-rising volume is
the best pattern; shallow rises before high-tight flags do better; flag duration short); practitioner guides (retracement 10-34 % of
the pole; relative volume ≥ 1.5×). None of these is a tested NQ result. Read-only; research/programs/flag_web_ideas.py on
out/flag_battery2/base_feat.csv (arm D, NQ 2010-07 → 2026-11-05, feature columns) and NQ 1-minute bars.

Windows from the feature columns (chart minutes = tf): wick candle = the last flag bar, ending at the registration minute; flag = the
flag_bars chart bars ending there; pole = the pole_bars chart bars before the flag. Volume per minute in each.
W1 FLAG VOLUME DECLINES — flag vol/min < pole vol/min.
W2 FALLING THEN RISING — the flag's first-half vol/min > its second-half vol/min AND the wick candle's vol/min > the flag's average.
W3 SHALLOW PULLBACK — pull (flag retracement ÷ pole) ≤ 0.34.
W4 SHORT FLAG — flag bars ≤ the 2010-18 median.
W5 SHALLOW PRE-POLE RISE — the move from the 09:30 open to the pole start, in the trade direction, ÷ ATR, ≤ its 2010-18 median.
W6 POLE RVOL ≥ 1.5 — pole vol/min ≥ 1.5 × vol/min from 09:30 to the pole start (pole starts after 09:35 only).
PASS (the battery-2 rule): kept − dropped ≥ +0.15 R per trade in BOTH 2019-22 and 2023-26, same sign in 2010-18, within-year
permutation p ≤ 0.0083 (6 tests), and the dropped trades' total R in 2019-26 ≤ 0.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_web_ideas.py → out/flag_web_ideas.txt; 1,452 trades). **All six FAIL.**
kept − dropped per trade, 2010-18 / 2019-22 / 2023-26 (2019-26 p):
W1 flag volume below pole −0.27 / −0.78 / −0.00 (0.73) — 95 % of flags already have it; the few that don't did better.
W2 falling-then-rising volume +0.43 / +0.83 / +0.13 (0.095) — positive in all three eras but only ~10 % of flags (31 / 40 kept in
   2019-22 / 2023-26) and short of p 0.0083; as a filter it throws away +220 R. A forward-watch candidate for a SIZE tilt, not a filter.
W3 shallow pullback ≤ 34 % +0.17 / −0.02 / −0.17 (0.61). W4 short flag +0.28 / −0.07 / −0.56 (0.84). W5 shallow pre-pole rise
   +0.29 / −0.08 / +0.50 (0.24). W6 pole RVOL ≥ 1.5× rare (26 flags) and worse (p 0.93).
The stock-chart rules do not transfer to 1-5 m NQ flags on the gap side; the rule stays as it is.
