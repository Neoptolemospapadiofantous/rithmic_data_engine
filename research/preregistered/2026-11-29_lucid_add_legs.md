# Lucid Pro 50K: add the gap retest and the S4 short to the funded book? (pre-registered 2026-11-29, before any run)

Founder: "ok for lucid what should we add" → "run the lucid test".

## Why
2026-11-27 (`2026-11-27_pass_big_fund_small.md`): evaluation on NY flags at 2 NQ, funded "all four at 1 MNQ each" (flags, 10:00 hold,
cascade, weak-day long) PASSED — 61 % paid within 6 months at a $50 evaluation. 2026-11-19: adding trades is the only lever that moved the
first-payout clock (the 40 % best-day rule wants more separate winning days). Two trades with a measured edge are not in the book: the gap
retest (edge_lab PASS, ~114 a year) and the S4 day short with a 0.5 ATR stop (edge_lab PASS today, ~25 a year). Do they make the first
payout come sooner without costing more evaluations?

## Method — `pass_big_fund_small.py`'s account code reused UNCHANGED
Its source up to its book list is executed as is (lists, costs, slippage, `pipeline`: Lucid Pro 50K, $2,000 trail to the $100 lock,
$1,200 daily limit, $3,000 target, $2,100 buffer, 40 % best day, $500 minimum, first payout = stop; $300 budget; starts = every session
2021-11-26 → 2025-11-05). Evaluation unchanged: NY flags at 2 NQ. Only the funded book changes. Two lists are added the same way the
cascade and weak-day long are (gross points − 0.25 cost − 2 × slip ticks):
- GAP: `edge_lab_filled/out_filled/reports/gap_or_retest__full.wf_trades.csv` (the walk-forward trades of the same run as the cascade).
- S4: walk-forward trades of `ideas/s4_short_stop.json` with no end date, on `edge_lab_filled/cache`, exported once by this program into
  `out/lucid_add_legs/`. Walk-forward trades are chosen month by month from earlier months only; S4's 2025-26 was in its discovery sample,
  so ERA2 for S4 is not clean — stated, not corrected.

## Books (MNQ per leg)
- B0  flags 1 · hold 1 · cascade 1 · weak 1      (the 2026-11-27 pass; the baseline)
- B1  B0 + gap 1
- B2  B0 + gap 1 + S4 1
- B3  flags 1 · hold 2 · cascade 1 · weak 1 + gap 1   (the deployed plan's sizes, plus the gap retest; no verdict as a baseline)

## An added book passes when ALL hold (S1 = 1 tick slip, $50 evaluation, main starts, unless stated)
1. The five checks of 2026-11-27 (paid ≤ 6 mo ≥ 50 %; net > 0 at $50 and $103.20; both eras ≥ 35 % and net > 0; beats the evaluation-at-
   funded-size control by ≥ 10 points; S2 net > 0).
2. Paid ≤ 6 months beats B0 by ≥ 5 points, in the main starts AND in each era.
3. Evaluations bought ≤ B0's + 0.3.
VERDICT: PASS (books …) if B1, B2 or B3 passes, else FAIL. A pass changes the plan only by the founder's decision; the bot cannot yet run
five legs on one account.

## Printed without a verdict
Every book at S0 / S1 / S2 × $50 / $103.20; median months to first cash; the 2020-21 unseen starts; per-leg trades a year in the window.

Program research/programs/lucid_add_legs.py → out/lucid_add_legs.txt. One run.
