# Lucid Pro 50K — add the volume-confirmed small-box break to the funded book (pre-registered 2026-11-29, before the run)

Founder: "remember the box theory for ranges?" → "yes test it on the lucid account".
The only box idea that held (2026-11-20_small_box_volume.md + 2026-11-20_small_box_validate.md): a small box whose volume DRIES UP
(second half ≤ 0.8 × first half) and whose break bar is LOUD (≥ 1.5 × the box's mean 1-minute volume), taken WITH THE DAY
(gap side, close on that side of the 09:30 open by ≥ 0.30 of the range so far, on that side of VWAP). The ledger kept it as a
long-side forward candidate and said to skip breaks against the prior 15-minute move. Never tested on an account.

Program research/programs/lucid_box_volume.py → out/lucid_box_volume.txt (+ out/lucid_box_volume/box_trades.csv). Read-only.

## Trades (the 2026-11-20 code and definitions, unchanged)
NQ 1-minute hole-filled cache, RTH, entries 09:45-15:00, entry at the next bar's open, one position at a time per cell, stop = the
box's opposite edge (1 R floored at 0.05 × ATR14), the /flags bracket: half off at +1 R, the rest stop to entry, flat 15:54.
Box sizes: S = 0.10 ATR14, 10+ minutes · M = 0.20 ATR14, 20+ minutes. A break AGAINST the pole (the 15 minutes before the box moved
≥ the box width limit against the break) is skipped in every cell.
Size on the account: 2 MNQ (the scale-out needs two contracts); points per contract = the mean of the two halves.
Costs as the account code charges every other list: $5 a contract + `slip` ticks on entry and exit (0.50 pt × slip per round trip).

## Cells (3 verdict looks)
- X1 M box, long only (the ledger's candidate)
- X2 M box, both sides
- X3 S box, long only
Each is ADDED at 2 MNQ to the plan's funded book: flags 1, 10:00 momentum 2, cascade 1, weak-day 1, gap retest 1 (the baseline, B0).
Evaluation unchanged (NY flags at 2 NQ). Account code: pass_big_fund_small.py executed unchanged, as in 2026-11-29_lucid_add_legs.md.
Note: that account code's evaluation has no wide-stop skip and no pass exit; both sides of every comparison share it.

## Pass (each cell on its own)
All of: (1) the 2026-11-27 five checks hold for the new book (paid ≤ 6 months ≥ 50 % at S1 $50; mean net > 0 at $50 and $103.20;
both eras paid ≥ 35 % and net > 0; ≥ 10 points above the control; net > 0 at S2); (2) paid ≤ 6 months beats B0 by ≥ 5 points on the
main starts AND both eras; (3) evaluations bought ≤ B0 + 0.3.
Printed without a verdict: the leg alone (points per trade, trades a year, by period), its daily-result correlation with each other
leg and the share of its days that also have a flag / 10:00 / gap retest trade, the worst day of the new book, unseen starts 2020-21.
A PASS is a candidate for a dry forward record, not a rule for Monday. No other sizes, thresholds or sides after this run.

## Results
### Run 2026-11-29 (out/lucid_box_volume.txt)
**FAIL, 0 of 3.** Paid ≤ 6 months vs the plan book (83 % main / 72 % starts → 2023 / 96 % starts 2024-25):
X1 M box long 85 / 75 / 96 (+2 / +3 / 0) · X2 M box both sides 84 / 75 / 94 (+1 / +3 / −2) · X3 S box long 82 / 72 / 94 (−1 / 0 / −2).
All five base checks hold for every book; none beats the baseline by 5 points. Worst funded day gets worse: −$1,202 → −$1,469 (X1, X2), −$1,368 (X3).
The leg alone, net points per contract (S1): X1 +1.17 / +14.17 / −3.82 (2010-19 / 2020-24 / 2025-26; 38-57 a year, win 54 / 63 / 48 %),
X2 +0.59 / +9.21 / +2.32, X3 +0.09 / +4.62 / +3.85. The M box is a 2020-24 result; its mean stop since 2024 is 68 pts.
Overlap: 74-78 % of box days also have a flag, 65-69 % a cascade or gap retest; daily correlation with each leg +0.03 … +0.23.
Closed: the volume-confirmed box break is not added to the funded book. No other sizes, thresholds or sides.
