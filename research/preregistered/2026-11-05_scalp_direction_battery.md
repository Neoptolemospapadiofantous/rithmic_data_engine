# 2026-11-05 — Short-term direction battery: 10 ideas around the founder's scalps (written before the run)

Founder, after two 1 NQ shorts (10-pt stop, ~20-pt target, +2.0 / +1.93 R) on a −0.8 ATR gap-down trend day: "I saw the behaviour of
the candles … short term direction" → "test all". On that day a RANDOM short with the same bracket won ~40 % (+0.2 R before cost,
4,000 tick-level entries 09:35-11:00) — so every idea here is scored against random entries in the same direction on the same day.
Read-only; research/programs/scalp_direction_battery.py → out/scalp_direction_battery.txt. NQ 1-minute cache 2010-07 → 2026-10.

Common definitions
- ATR = mean RTH (09:30-15:59) high − low of the previous 14 sessions (range, not true range). Stops and targets in ATR; COST in
  points at the time: 1.36 pts + 0.5 pts when the stop is hit, so net R = (pts − cost) / stop.
- Bracket: stop s, target 2 s (1:2), from the fill; exit at 15:55 at the close if neither is hit. On 1-minute bars, a bar that touches
  both stop and target counts as a LOSS (conservative); the share of such bars is reported — at tight stops it is large, so the result
  is a LOWER bound there.
- Direction "with the day" = sign(last close − 09:30 open) at the signal bar. A-DAY = at the 10:00 candle close the path is straight
  (|close − open| / range so far ≥ 0.55) AND price is on the gap side (gap = 09:30 open − prior RTH close); A-day direction = the gap's.
- Eras: 2010-18 (pick), 2019-24 (confirm), 2025-26 (one look).

Ideas
1. BASELINE: 5 random minutes per day in 10:00-11:00, with the day's direction (A-day direction on A-days), stop 0.022 ATR (today's 10 pts).
   Reported: A-days vs other days. Not judged — it is the bar.
2. STOP SIZE: idea 1's entries at stops 0.01 / 0.022 / 0.05 / 0.10 / 0.20 ATR. Not judged — it maps noise vs stop.
3. IGNITION: a 1-min bar ≥ 2 × the session's average 1-min range so far, closing in its 25 % extreme with the day's direction → enter the
   next bar's open. 4. PAUSE → BREAK: two inside bars after a mother bar, then a bar that breaks the mother's extreme with the day →
   fill at the mother's extreme + 1 tick. 5. FAILED PUSH: a bar pokes beyond the previous bar AGAINST the day and closes beyond the
   previous bar's other extreme (back with the day) → next open. 6. RUN OF CLOSES: 3 / 4 / 5 one-minute closes in a row with the day
   → next open. Ideas 3-6: window 09:45-11:00, one position at a time, stop 0.05 ATR (main) and 0.022 ATR (reported).
   PASS (each of 3-6, main stop): net R ≥ the same-day same-direction random baseline (idea 1 entries, window 09:45-11:00, same stop)
   + 0.10 R in BOTH 2010-18 and 2019-24, difference t ≥ 2 on 2019-24, net > 0 on 2019-24 AND on 2025-26.
7. TIME OF DAY: idea 1 entries split 09:45-10:15 / 10:15-11:00 / 11:00-12:00 on A-days and other days. Reported, not judged.
8. A-DAY CLASSIFIER at 10:00: |gap| / ATR bins (< 0.25 / 0.25-0.5 / ≥ 0.5) × straight-on-gap-side (yes / no) → move 10:00 → 15:59 in the
   gap's direction (ATR) and the share of days that travel ≥ 0.5 ATR further. Reported, not judged.
9. SCALP vs HOLD vs SPLIT on gap-side wick flags (out/wick_flag_replay_A_feat.csv, its entry / wick stop / measured-move target,
   re-simulated on bars from the bar after the fill): 2 R target vs the measured move vs half each; A-days (entry ≥ 10:00) vs other.
   PASS: an exit beats the measured move by ≥ +0.05 R in both 2010-18 and 2019-24 within its day group.
10. HOLD IF IT GOES STRAIGHT: on the same flags, 10 bars after the fill: if MFE ≥ 1 R and MAE ≤ 0.3 R hold to the target, else exit at
   that bar's close. Control: hold a RANDOM subset of the same size. PASS: beats always-hold AND the random control by ≥ +0.05 R in
   both 2010-18 and 2019-24.
Multiple testing: ~10 new looks (scalp family is new; the flag family is at ~260). A pass is a candidate for a tick-level re-test
(1-minute bars cannot order a 10-pt stop inside a 60-pt bar) and a paper variant — never a change to a running arm.
