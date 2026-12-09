# The open scalp: trail, break-even, or a different target — pre-registered 2026-12-09 06:20 ET, before any run

Founder 2026-12-09: "what about trail or 1R". The scalp as tested already takes 1 R (target = stop = 1.5 × ATR14(1m)). This compares
other exits on the SAME entries, on the tape (NQ.c.0 trades + quotes 2023-03 → 2026-03, …/open_ticks), market entry at the ask 250 ms
after the signal minute closes, EVERY signal taken on its own (so each exit sees identical entries and the comparison is paired).
R = 1.5 × ATR14(1m). Fee 0.288 pt. Time exit at 30 minutes at the bid unless stated.
  E1  target 1 R, stop 1 R                         (the scalp as it is)
  E2  target 0.5 R, stop 1 R
  E3  target 2 R, stop 1 R
  E4  no target, stop 1 R
  T1  trailing stop 1 R behind the best price, no target
  T2  stop 1 R; once +0.5 R is reached the stop trails 0.5 R behind the best price, no target
  T3  stop 1 R; at +0.5 R the stop moves to the entry price; target 1 R
  T4  trailing stop 1 R, no target, held to 15:40 UTC data end is NOT available → held 60 minutes instead
Honest stop fills (the 2026-11-28 lesson): a stop — fixed or trailed — fills at the PRICE OF THE TRADE that triggers it, never at the
stop level; the stop is set from the best price BEFORE that trade. A target fills only when a trade prints above it.

Seven alternatives against E1. PASS for an alternative only if (a) its paired difference from E1, on daily sums, has t ≥ 2.7
(seven looks) AND (b) its own mean is above zero with t ≥ 2.0. Printed for each: trades, mean points and R, win rate, t, the paired
difference from E1 and its t, the share of exits by kind.
Program research/programs/open_scalp_exits.py → out/open_scalp_exits.txt.
