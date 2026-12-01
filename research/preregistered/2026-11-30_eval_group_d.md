# Evaluation: group D of the 2026-11-30 list — the recent market and ATR (2026-11-30)

Founder 2026-11-30: "do all the test in the list if any left". Left of the 50: D (39–42), E (43–47, live measurements — recorded
separately from the bot's own fills, no program) and F (48–50, funded stage — not run here: 48 and 49 were answered under Lucid Pro
rules on 2026-11-27 / 11-29, and Tradeify Growth's funded payout rules are not confirmed).

Program research/programs/eval_group_d.py → out/eval_group_d.txt. It runs the shared code of eval_abc.py (bars, paths, the
evaluation, the judge, the random selection) unchanged, on the live list `flags_abkcfg_trades.csv`. Live rule: NY 1-minute flags, gap
side, ≤ 2 a day, 20 MNQ, skip a stop over 30 pts, pass exit +1.5 pts, day flatten −$1,100, $2,000 end-of-day trailing room, target
+$3,000. Starts MAIN 2021-11-26 → 2025-10-31, RECENT 2025-11-03 → 2026-09-30. LIVE must reproduce 52 % / 48 % within 1.5 points, else
INVALID. ATR = mean high−low of the prior 14 NY sessions (known before the open).

## Measurements (reported, not judged)

- D39 by year 2022–2026: flags, mean ATR, mean stop in points and in ATR, share skipped by the 30-pt stop cap, share reaching +75 pts
  before the stop, share reaching +0.20 ATR and +0.30 ATR before the stop. Question: is the 2026 rise in +75 hits only the larger ATR?
- D40 by ATR third (thirds of the prior 250 sessions' ATR, known before the open) and period: flags with a stop ≤ 30 pts, share
  reaching +75 pts before the stop, net points per flag.
- D42 the live rule's pass rate in consecutive blocks of 60 starts: lowest, median, highest block; the blocks in order; the
  correlation between one block and the next.

## Judged (7)

- D40 trade flags only on low-ATR-third days / middle / high (day filters, with the random selection of the same number of flag days).
- D41 the flag's target replaced by k × ATR for k = 0.15, 0.25, 0.35, 0.50 (the pass exit still caps it). Also printed for each: the
  pass rate of the starts that fall on low-ATR-third days. Approximation: the list's second flag of a day is kept as it is, although a
  farther target could still be open when it forms.

## Decision rule, fixed before the run

RECOMMENDED only if ALL hold: pass rate ≥ LIVE + 5 points on MAIN and on RECENT; median sessions to pass ≤ LIVE + 5; pass rate ≥ LIVE
in at least 4 of the 5 start years 2022–2026; for the D40 filters, MAIN pass rate at or above the 95th percentile of 100 random
selections of the same number of flag days (run only when the first condition holds).

VERDICT: PASS n of 7 / FAIL 0 of 7. A RECOMMENDED variant is a candidate for a forward check, not a config change.
