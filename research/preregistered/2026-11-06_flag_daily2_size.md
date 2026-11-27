# 2026-11-06 — One to two flags a day, with size (written before the run)

Founder: "with size" (after 2026-11-06_flag_daily2.md). Same pool, picks and account model; the sizes change. Read-only;
research/programs/flag_daily2_size.py. TOP = a flag whose cell score (flag_daily2's shrunk prior R) is ≥ the 80th percentile of the
scores of every flag in earlier years (cut refreshed yearly, earlier years only) and > 0. Contracts = round(risk ÷ (stop × $2)), 1-20 MNQ.
S1 D3 (first two with the gap) at a flat $260 risk.
S2 D3 with a size tilt: $260 on TOP flags, $130 on the rest.
S3 D3 with a stronger tilt: $390 on TOP, $130 on the rest.
S4 D2 (first two, any side) sized by side: gap side $130 ($260 if TOP), against the gap 1 MNQ — reaches ~1.3 a day while the
   no-edge flags stay tiny.
Plans: alone and M · M · C · F, at 50 % and 0 % edge, 2019-24 / 2025-26; vs the current best (arm D, $130).
Adopted as a paper candidate only if, at 50 % edge, P(never paid) is ≥ 3 points lower than the current best in BOTH periods, P(paid ≤ 6
months) not lower, and the zero-edge rows do not show the same gain.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_daily2_size.py → out/flag_daily2_size.txt). **FAIL — no size scheme meets the rule.**
TOP flags are 34 % of D3's picks; R per trade TOP vs rest +0.30 vs +0.45 (2019-22, reversed), +0.45 vs +0.23 (2023-26) — the tilt has
nothing stable to lean on.
At 50 % edge, P(never paid) 2019-24 / 2025-26 (current best: alone 75 / 100 %, M · M · C · F 6 / 27 %):
- alone: S1 83 / 60 %, S2 74 / 90 %, S3 75 / 100 %, S4 59 / 60 % (paid ≤ 6 mo 24 / 40 %). S4 is lower in both periods, but at ZERO edge
  it also falls (98 → 70 %, 100 → 60 %): the gain is more tries and more variance, not edge → fails the zero-edge clause.
- M · M · C · F: S1 12 / 20 %, S2 10 / 20 %, S3 13 / 20 %, S4 11 / 23 % — every one worse than 6 % in 2019-24.
