# Backlog batch 1 — the new, bar-testable items of the 2026-11-22 test backlog (pre-registered 2026-11-22)

Founder: "build it. do all tests and markov chain for regime classification". Written after the day-type Markov run
(2026-11-22_day_type_markov.md: actual day type sorts flags, yesterday's type predicts nothing) and before any result below.
The backlog's other items are already closed in research/README.md (see research/backlog_2026-11-22.md for the mapping).

Data: NQ 1-minute hole-filled cache, RTH 09:30–16:00, sessions ≥ 350 bars; ATR14 = mean of the prior 14 RTH ranges.
Periods 2010-19 | 2020-24 | 2025-26 unless stated. Cost $5 a contract = 0.25 pt per trade. Flags = the replay's own trade
list (arm F, abk_flags config, 3,178 flags), R = (pts − 0.25) / |entry − stop|. BOX = the 2026-11-19 range: longest run of
1-minute bars inside a band of 0.20 × ATR14; "20+ box" = age ≥ 20 minutes at the previous bar.
Flag rules (as before): a group is a FILTER if it loses (< 0 R) in all three periods with ≥ 40 / 40 / 20 flags; a SIZE HINT if it
is ≥ 0.15 R below the other flags in all three periods (same minimum counts); otherwise read only.
Trade rules: PASS = mean net > 0 with t ≥ 2 in all three periods. When a bar touches stop and target, the stop counts.

## T2 (backlog #2) — day type SO FAR at the flag's entry
Flags entered at 10:30 or later. The Step-0 rules of the Markov test applied to the session from 09:30 to the minute before
the entry (range so far; RANGE vs CHOPPY split at range so far ≥ 0.5 × ATR14). Also: flag side WITH vs AGAINST the net move so far.

## T9 (backlog #9) — fade the edges of a 20+ box
Bar opens inside a 20+ box of height ≥ 0.05 × ATR14 and touches one edge (not both): limit entry at the edge against the move,
stop 0.10 × ATR14 beyond the edge, target (a) the box middle, (b) the far edge. One position at a time, entries before 15:30,
flat 15:55. On the entry bar only the stop is checked.

## T42 (backlog #42) — break, then retest
After a close outside a 20+ box: within the next 15 bars a bar trades back to the broken edge and closes outside it → enter at
that close in the break's direction, stop 0.10 × ATR14 inside the edge, target 2 R, flat 15:55. Cancelled if a bar closes more
than 0.10 × ATR14 back inside. One position at a time.

## T6 / T7 (backlog #6, part of #7) — order flow at the break of a 20+ box (2023-03 → 2026-03; groups 2023 | 2024 | 2025-26)
Outcome: the next 30 minutes in the break's direction, in ATR. Signals at the break, signed by the break's direction:
(1) delta share of the break bar (2·buy − vol)/vol; (2) relative volume of the break bar vs the same minute's mean over the
prior 20 sessions; (3) book imbalance (mbo_1m qty_imbalance) in the minute before the break; (4) cancel-to-add ratio in the
minute before. PASS for a signal = top tercile − bottom tercile has the same sign in all three groups with t ≥ 2 in each
(terciles within the group). Large-lot share, offers pulled vs refreshed, and absorption (#43) need a raw MBO pass: NOT in this batch.

## T10 / T12 (backlog #10–12) — the box and the flags
T10: a 20+ box was broken in the 15 minutes before the flag's entry — WITH the flag's side / AGAINST it / no break.
T12: the flag enters while price is in a 20+ box (age at the minute before): entry still INSIDE the box vs entry OUTSIDE it
(the flag's trigger is the break). #11 (pullback to the edge) is reported as a count inside T10 only.

## T21 / T22 (backlog #21–22) — correlation map (description + the adding rule)
Daily result per book (0 on days without a trade): flags (sum of R), and the walk-forward trade lists on the same cache
(net_pts): scalp_m1_1000 (10:00 momentum), gap_or_retest, gap_breakout, weak_day_long, cascade_noon. Pearson correlation of
each with the flags, and each book's mean on the flags' worst 10 % of flag days. Rule #22 label per book: ADDS if
|correlation| ≤ 0.20 and its mean on those worst days is ≥ 0.

One run. No other thresholds, bands, windows or targets after this run.
