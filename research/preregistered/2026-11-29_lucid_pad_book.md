# The Lucid Pro funded book as the /flags pads trade it (pre-registered 2026-11-29, before any run)

Founder: "do A and B" (after the pad-parity audit: A = pads match the tested rules where they added an untested gate; B = re-run the
funded replay on what the pads actually trade).

## Why
The plan's funded figures (paid ≤ 6 months 83 / 72 / 96 %) come from edge_lab WALK-FORWARD lists. The pads a hand trader follows are
FIXED rules: the 10:00 pad is the scale-out (half off at +1 R, runner's stop to entry), not the hold of the list; the gap-retest pad
always uses a 0.25 ATR stop and has no roll-window skip; the cascade pad is one fixed variant (k1 0.25, k2 0.30, stop 0.25 ATR, 2 R) the
list never used; the weak-day pad is close ≤ 30 % of the range and VIX ≥ 20. Two questions: does the pad book deliver the plan, and
should the 10:00 pad show the hold instead?

## Pad rules as edge_lab specs (one variant each, full history, the filled cache; written to out/lucid_pad_book/)
- M10 scale-out: `inputs_hold/hold_m1_1000.json`'s check without `!rollwin`, stop 0.15 × ATR, `partial_r 1`, target 50 R, flat 15:55.
- M10 hold (the alternative pad): the same check, stop 0.15 × ATR, no partial, no break-even, flat 15:55.
- Gap retest: `ideas/gap_or_retest.json` without `!rollwin`, stopk 0.25, target 2 R (the path gate is information only since today).
- Cascade: `ideas/so_cascade.json` with k1 0.25, k2 0.30, stopk 0.25, rr 2.
- Weak-day long: `ideas/weak_day_long.json` with x 0.3, v 20 (no stop, as the list; the pad's hard stop is not modelled).
Every trade of the single variant is used (`<id>.trades.csv`), not a walk-forward subset. Flags: the stored list (the pad = that list).

## Books — `pass_big_fund_small.py` account code unchanged; evaluation flags at 2 NQ; S1; $50; starts 2021-11-26 → 2025-11-05
- L0 the plan on the research lists (reference).
- P1 the pads as built: flags 1 · M10 scale-out 2 · cascade 1 · weak 1 · gap retest 1 MNQ.
- P2 the same with the 10:00 leg as the fixed HOLD at 2 MNQ.

## Verdict
- Q1 PAD BOOK HOLDS when P1's paid ≤ 6 months is within 5 points of L0 on the main starts and within 8 points in each era; else
  SHORTFALL (the gap is printed).
- Q2 SWITCH THE 10:00 PAD TO THE HOLD when P2 − P1 ≥ +3 points on the main starts and ≥ −3 points in each era; else KEEP THE SCALE-OUT.
VERDICT line: both answers. A pad changes only on the founder's word.

## Printed without a verdict
Per leg: trades a year and mean $ a trade since 2021-11, pad rule vs research list. Per book: paid ≤ 6 months main / eras, median
months, evaluations, mean funded day, days below −$600.

Program research/programs/lucid_pad_book.py → out/lucid_pad_book.txt. One run.
