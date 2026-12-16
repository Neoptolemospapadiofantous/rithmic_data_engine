# The leg-POC retrace as the ENTRY on 10:00 path-agree days, 10–40 point bracket (pre-registered 2026-12-16, before any run)

Founder 2026-12-16, after `leg_poc_retest` (FAIL 0 of 4 on all mornings): "test this on the https://claude.ai/artifact/9BmfqgsRgMnHn2MRpyKoC6"
— the page of the 10:00 market entry on path-agree days. Read as: on those days, in the gap's direction only, enter on the retrace into
the leg's POC instead of at the 10:00 open, and compare.

## Test (program leg_poc_path_days.py; NQ ticks `all_ticks/`, 2023-03 → 2026-03)
Days and side: exactly `or30_box_break_pts.py` (box and path from the ticks, |path| ≥ 0.55 with the gap's sign; its gap table and `exit_pts` are executed).
Structure and profile: exactly `leg_poc_retest.py` on 1-minute bars from 09:30 (gap up: higher low → higher high, buy the retrace into the
POC of that up leg; mirror for gap down). Only setups confirmed from 10:00:00; limit valid until a new leg extreme or 11:30; the FIRST filled
setup of the day is the trade (one a day).
Scored two ways: (1) 1:1 bracket of 10 / 20 / 30 / 40 points from the fill, target one tick through, stop at its print, flat 12:00, cost 0.25 pt —
the same fills as the page; (2) the video's own stop (one tick beyond the swing) with the leg extreme as target, in R (printed, not judged).
Controls on the same days: MARKET = first print from 10:00:00 + one tick (the page's trade) · MID = limit at the leg's midpoint · RANDOM =
a uniform price in the middle 80 % of the leg (seed 20261216), each as its own first-fill-of-the-day stream.

## Verdict — 4 cells (POC × bracket)
A cell PASSES when: mean points after cost > 0 in each of 2023-03→24-03, 24-04→25-03, 25-04→26-03 · ≥ 20 trades in each · t ≥ 3.0 ·
above the MARKET and the MID mean in each period. VERDICT PASS if any cell passes. A pass is a candidate for a forward record only.
Limits known before the run: ~170 days; the swing rule and bins are ours.
