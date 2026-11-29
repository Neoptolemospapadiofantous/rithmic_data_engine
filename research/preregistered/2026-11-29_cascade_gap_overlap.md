# Cascade and gap retest in the same funded book: one trade when they overlap? (pre-registered 2026-11-29, before any run)

Founder (from the /flags pads, both stopped on the same long): "seem to be very correlated" · "check our strategies and try to improve".

## Why
The Lucid Pro funded book holds the strong-open cascade and the gap retest at 1 MNQ each. Both ride the morning direction; monthly
correlation +0.39 (measured 2026-11-29), and on some days they are the same entry with the same stop (2026-11-03: both long 28,418.50
at 11:00, both stopped −120 pts). Two copies of one trade double the loss on a bad morning and add little on a good one — or do they
add separate winning days the 40 % best-day rule needs? Measure it on the account.

## Data and account (unchanged from `2026-11-29_lucid_add_legs`)
`pass_big_fund_small.py` account code executed unchanged; evaluation = flags at 2 NQ; S1, $50, starts 2021-11-26 → 2025-11-05, eras
2021-23 / 2024-25. Funded legs: flags 1 · hold 2 · weak 1 MNQ always; cascade and gap retest from their edge_lab walk-forward lists
(`so_cascade__full`, `gap_or_retest__full`, with entry_epoch).

## Books
- P0 the plan: cascade 1 + gap retest 1, both always.
- P1 first signal owns the pair: on a day both trade, only the one that enters first is taken (same minute → the gap retest).
- P2 same-side only: on a day both trade on the SAME side, only the first is taken; opposite sides → both.
- P3 gap retest only (no cascade).   P4 cascade only (no gap retest).

## A book beats the plan when EITHER holds
(a) paid ≤ 6 months ≥ P0 + 3 points on the main starts and not below P0 by more than 3 points in either era; or
(b) paid ≤ 6 months within 2 points of P0 (main) and 3 points (each era), AND the funded book's days below −$600 (2021-11 →) are at
    least 25 % fewer than P0's.
VERDICT: PASS (books …) if any book beats the plan, else FAIL. A pass changes the plan only on the founder's word.

## Printed without a verdict
Overlap description: days each trades, days both trade, same side %, same entry minute %, both win / both lose / split %, daily
correlation of their $ results (all days and both-trade days). Per book: paid ≤ 6 months main / eras, median months, evaluations,
funded-book mean day, worst day, days below −$600 and below −$1,200.

Program research/programs/cascade_gap_overlap.py → out/cascade_gap_overlap.txt. One run.
