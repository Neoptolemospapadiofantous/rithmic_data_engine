# 2026-10-31 — Rest-of-day predicts the last half hour (Baltussen, Da, Lammers & Martens, JFE 2021), daily, NQ and ES
Written before the run. rROD = price at 15:30 ET / prior RTH close − 1. Every day: enter at the 15:30 bar's open in sign(rROD), exit at
the 15:59 close. Variants (fixed now): all days · only when |rROD| ≥ 0.5 × the day's 14-day mean |rROD| (big days). 1 contract, cost NQ 1.0 /
ES 0.35 pt. Periods 2011-18 / 2019-24 / 2025-26; control = the reversed side. PASS = positive after cost in all three periods on NQ AND ES.

## Results (out/last_half_hour.txt) — FAIL
NQ all days −0.72 / +0.18 / −9.84 pts (2011-18 / 2019-24 / 2025-26), ES −0.19 / +0.12 / −1.70; before cost +0.3 / +1.2 / −8.8 (NQ).
The momentum into the close is too small to pay 1 pt since 2011, and in 2025-26 it REVERSES (reversed side NQ +7.84, ES +1.00 per day,
t ≈ 3 on 313 days). Not tested for: a post-hoc 2025-26 reversal is a hypothesis (0DTE dealer long-gamma pinning is the published
explanation), forward-test only.
