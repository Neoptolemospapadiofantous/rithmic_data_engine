# Buy the dip in the morning, with the gap or against it (2026-11-30)

Founder 2026-11-30, after the day's second flag was stopped, price fell 120 pts under the entry and then came back above it:
"lets test this. buy low against the gap or with".

Program research/programs/dip_buy_gap.py → out/dip_buy_gap.txt. NQ 1-minute bars 2010-07 → 2026-11-27 (edge_lab_live cache), NY session.
- Direction D: WITH = the side of the morning gap (09:30 open vs the prior full session's 15:59 close); AGAINST = the other side.
- Signal (09:30–11:29, first one of the day): a 1-minute close at least k × ATR away from the session's extreme so far, against D
  (D long: k × ATR under the session high; D short: k × ATR over the session low). ATR = mean high−low of the prior 14 NY sessions.
- Trade: enter in direction D at the next bar's open; stop 0.10 ATR; target = that session extreme; else out at 15:55.
  Cost 0.75 pt (the $5 a contract + 1 tick each side), + 0.25 pt on a stop. Result in R (÷ the stop distance).
- k = 0.10, 0.15, 0.20, 0.25 → 8 cells (WITH / AGAINST × 4).
- Control per cell: the same direction, stop (0.10 ATR) and target distance (k ATR) entered at every 5th minute of 09:30–11:29 on
  every day — what that side earns without waiting for the dip.
- Periods: P1 2010-07 → 2019-12, P2 2020-01 → 2026-11. RECENT 2025-11 → reported.

## Decision rule, fixed before the run
A cell PASSES only if: net mean R > 0 with t ≥ 2.0 in P1 AND in P2; its mean R is above the control's in both periods; and its
pooled one-sided p survives Holm over the 8 cells at 0.05.
Reported for every cell without a verdict: the Tradeify Growth 50K evaluation traded with this one trade a day at $600 risk
(MNQ = floor(600 ÷ (stop × $2)), pass exit, starts 2021-11-26 → 2026-09-30) next to the live flags' 52 % / 48 %.
A pass is a candidate for an engine build and a forward test; nothing here changes the live bot.
