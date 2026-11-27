# 2026-11-05 — Optimize the gap-side flag strategy level by level (written before the run)

Founder: "I wanna improve each category as much as possible … different variants of the strategy as a whole and choose which one I
prefer … to get payouts faster from props" → "lets optimize each level first and then lets create the packages".
Read-only; research/programs/flag_level_opt.py → out/flag_level_opt.txt.

Trades: gap-side flags of out/wick_flag_replay_A_feat.csv (arm A replay, 1-5 m, one position at a time), re-simulated on 1-minute
bars from the bar after the fill with research/programs/scalp_direction_battery.py's leg() (checked 2026-11-05: gross matches the
replay +0.33 vs +0.34 R, 99.9 % same outcome). Cost "today": 1.36 pts + 0.5 on a stop, scaled to ATR 400. Approximations stated: a
level that changes the stop or exit keeps arm A's trade list (a real engine would sometimes take a different next flag), and
1-minute bars cannot order a stop and target inside one bar (counted as the stop).

Each level is optimized ALONE, all other levels at the baseline (arm D-like: all gap-side flags, wick stop, 1× measured move, all
flags of the day). Candidates (fixed here):
- L1 CONTEXT: all · drop non-A-day flags after 10:00 (A-day = straight ≥ 0.55 on the gap side at the 10:00 close) · A-day ≥ 10:00
  only · before 10:00 only · skip mega-cap earnings sessions (inputs_earnings/megacap_earnings_edgar.txt, release between the prior
  16:00 and 09:30) · |gap| ≥ 0.25 ATR · |gap| ≥ 0.5 ATR · |gap| < 0.5 ATR.
- L2 WINDOW (entry time): 09:45-10:00 · 09:45-10:30 · 09:45-11:00 (base) · 10:00-11:00 · 10:30-11:00.
- L3 STOP: wick (base) · max(wick, 0.05 ATR) · max(wick, 0.10 ATR) · skip flags whose wick stop < 0.03 ATR · skip flags whose wick
  stop > 0.20 ATR. (Target stays the measured move in points.)
- L4 EXIT: target 0.75 / 1 (base) / 1.25 / 1.5 / 2 × the pole · split halves 1 / 1.5 · 1 / 2 · 0.75 / 1.5 · no target (15:55).
- L5 DAY RULES: all flags · first flag of the day only · first two · stop after the first winner of the day (green stop).
- Entry and size are not here: entry needs ticks (separate test), size is judged in the account packages.

Per level: pick = best mean net R on 2010-18 (≥ 100 trades). IMPROVED only if the pick beats the baseline on 2019-24 by ≥ +0.05 R
(else the level stays at its baseline); 2025-26 reported once. PBO (CSCV, 8 year-blocks, 70 splits) per level; PBO > 0.5 = the
level's ranking is noise and it stays at baseline whatever the means say. Report per candidate: n, mean net R, win %, target-hit %,
longest losing streak, per era. Multiple testing: 5 levels × ~6 candidates ≈ 32 more looks on the family (~300 total); the
packages built from the winners are judged on the ACCOUNT simulation and the forward test, never on these numbers alone.
