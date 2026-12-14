# The three flag leads together: backtest, then a forward record (pre-registered 2026-12-14, before any run)

Founder 2026-12-14: "yes set up the forward tagging" · "has to be from backtesting to apply it for forwardtesting try also al 3".

## The three leads (each seen alone today / 2026-12-10; chosen in hindsight — C is the largest of 256 cells)
- A CREDIT: Baa − 10-year spread wider over 20 observations before the session (flag_day_leads G3).
- B M10: the 10:00 momentum signal fired that day on the flag's side; defined for entries from 10:00 (flag_day_leads G6); earlier entries = off.
- C CLEAR: NOT (overnight value-area low within 0.15 ATR14 ahead of the entry) (flags_node_pool ONVAL AHEAD ≤ 0.15, inverted).
SCORE = A + B + C (0-3).

## Part 1 — backtest of the combinations (one run)
Flags: exactly `flags_on_nodes.py` (gap-side list, entries < 11:00, stop ≤ 40, from 2011-07, no Fed / expiry-week days), sessions to
2026-12-11. R = (points − 0.25) / stop. Cells, kept against rest: A&B · A&C · B&C · A&B&C · SCORE ≥ 2. Reference: A, B, C alone, SCORE by value.
PASS per cell: kept ≥ 30 flags in P1 (2011-18) and P2 (2019-24), ≥ 8 in P3 (2025-26); kept mean R > rest mean R in P1, P2 and P3;
kept beats the same number of randomly drawn flags on P1 + P2, p ≤ 0.01 (5,000 draws, 5 cells). Verdict PASS when a cell passes.

## Part 2 — forward record (whatever Part 1 says; nothing here changes the bot)
`research/programs/flag_leads_forward.py`, nightly after the trade-list refresh (`flag-leads-forward.timer`, Tue–Sat 01:25 ET), tags
every flag of the same base from session 2026-12-14 on with A, B, C and SCORE, using the SAME functions as Part 1
→ `data/flag_leads_forward/{flags.csv,report.md}`. The Baa spread is re-read nightly from FRED into `data/regime/fred_live/`.
Judged ONCE, on 2027-12-14, for A, B, C and SCORE ≥ 2 (and for any Part 1 cell that passed): PASS if the kept class has ≥ 15 flags,
kept mean R > rest mean R and Welch one-sided p < 0.10. Fewer than 15 = "not enough", stays open one more year. Anything else = closed.
No rule, size or config change from this record before that date.

Programs research/programs/flag_three_leads.py → out/flag_three_leads.txt (one run) and research/programs/flag_leads_forward.py.
