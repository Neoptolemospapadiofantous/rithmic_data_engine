# 2026-11-04 — Five accounts as lottery tickets: bigger size, a daily profit cap and a daily stop, rotated

Founder: "I have 5 accounts, out of them we want 1 max 2 winning ones … treating them like a lottery ticket … a cap win on the day
for each one and rotate, possibly with max stop loss on the day." Written before the run. Read-only. Program
`research/programs/lottery_accounts.py` (fast_ideas2.py account model: Lucid Flex 50K, $45.15 discounted fee, 4 attempts per slot,
DLL $1,200, $2,000 EOD trail, 50 % evaluation consistency, funded 5 days ≥ $150, 50 % withdrawal ≤ $2,000, min $500, 90/10).

## Idea
Accept that most of the 5 accounts blow up. Each account trades bigger, but every day is capped: a profit target in $ (the day's cap)
and a stop in $ (the day's max loss). Accounts are run so they do not all win or lose on the same day ("rotate").

## Mechanics (fixed now)
- The books trade one position a day (first signal), so a daily cap is a take-profit at cap / size and a daily stop is a stop at
  stop / size, both on that trade. Reached when the trade's MFE (or MAE) reaches it. **If both the stop and the cap were reached the
  stop is assumed first** (pessimistic; bars give no order). Cost per contract unchanged; a stop exit pays the +0.5 pt stop slip.
- Half-edge shrink subtracts half the leg's yearly mean per contract after the exit rule (same as every 11-03 sim); zero-edge control.
- Evaluation grid: size 3 / 6 / 9 MNQ × day cap none / $750 / $1,000 / $1,500 × day stop none (DLL $1,200 only) / $600.
- Funded grid: plan (gap retest 0.75 R, 2 MNQ, no cap) / 4 MNQ cap $600 stop $600 / 6 MNQ cap $1,000 stop $900.
- Funded only on "amazing days" (founder, added mid-writing, still before any run): the funded account trades the gap retest 0.75 R
  ONLY on days known to be strong BEFORE the entry — A1 the live take/skip model says take; A2 the prior VIX close fell; A3 both — at
  2 / 4 MNQ, no cap. (Fewer trading days means the 5 × $150 days come slower; this measures whether the better days pay for it.
  Lucid inactivity rules are not modelled.)
- Rotation:
  R0 all 5 accounts trade the same book (M eval / gap retest funded), started a week apart (the current plan's shape).
  R1 one leg per account (pair, cascade, weak-day, gap retest 2 R on model-take days, high-PF pair) — the 5 tickets are less correlated.
  R2 round robin: signal day n goes to account n mod 5 only.
  Stage 1 runs the whole size × cap × stop grid with R0; stage 2 runs R1 and R2 on the stage-1 top 3.

## Reads
Portfolio of 5 over 12 months (starts every 5 sessions): P(≥ 1 account paid within 2 / 3 / 6 months), P(no account paid),
mean and median net $ (paid − fees), mean accounts paid. 2019-24 (selection) and 2025-26 (6 months only), half edge and zero edge.

## Decision rule
A setting replaces the plan if, at half edge 2019-24: P(≥ 1 paid ≤ 3 months) ≥ plan + 10 points, P(none paid) ≤ plan, median net ≥ plan;
2025-26 not worse than plan by > 5 points on P(≥ 1 ≤ 3 months); and the gain over plan at half edge exceeds the gain at zero edge (a gain
the zero-edge control also gets is the payout rules' shape, not edge — reported, not hidden). Selection on 2019-24 picks the best of 72
cells, so the 2025-26 read is the honest one.

## Results
(appended after the run)
Run 2026-11-04 ~10:50 ET as written (out/lottery_accounts.txt; 2019-24 = 125 portfolio starts, 2025-26 = 21 — noisy, overlapping).
Plan (5 × eval 3 MNQ, funded G2) at half edge: 2019-24 any paid ≤3 months 41 %, none paid 12 %, median net +$1,864; 2025-26 43 % / 10 % / +$1,795.

- **Bigger evaluation size loses**: 6 MNQ ≤3 months 37 % / none 40 %, 9 MNQ 26 % / 65 %. The best big cell (6 MNQ, cap $1,500) 49 % but none
  34 %, median +$484.
- **A daily stop of $600 hurts in every cell** (e.g. 3 MNQ 41 → 35 %, none 12 → 22 %); with a cap of $750-1,000 it is worse still. A cap of
  $1,500 (= the consistency limit) is neutral at 3 MNQ (38 % / 11 % / +$2,092). Caps below $1,500 slow the evaluation (26-30 %).
- **Funded with cap + stop (4 MNQ, $600/$600)**: 2019-24 45 % but none 33 %, median +$1,307; 2025-26 76 % / 10 % — but the zero-edge
  control also gets 2025-26 81 % → the payout rules' shape, not edge.
- **Rotation**: R1 (one leg per account) lowers "none paid" sharply (6 MNQ cap $1,500: none 34 → 2 %, ≤6 months 86 %, median +$1,606)
  at about the plan's 3-month speed (40 %), but 2025-26 median −$266 and the zero-edge control also drops none (59 → 25 %) — it is
  diversification across 5 different trades. R2 (round robin) is far slower (≤3 months 0-3 %): each account trades 1 day in 5.
- **Funded only on "amazing days"**: A1 model-take at 4 MNQ is the fastest cell of all in 2019-24 (54 % ≤3 months, median +$2,221, none
  28 %) but fails 2025-26 (none 43 %, median +$70) — same as funded_takeskip; zero edge also 42 % → mostly size. A2 VIX-fell 2 MNQ:
  slower in 2019-24 (28 %, none 12 %, median +$2,584) and better in 2025-26 (67 % / 5 % / +$2,405); A2 at 4 MNQ 2019-24 none 49 %.

**Verdict: NO setting passes the rule** (needs ≥ 51 % ≤3 months with none ≤ 12 % and median ≥ +$1,864 in 2019-24). The lottery framing
(size up, accept blow-ups) lowers the typical outcome again: more accounts lost, not faster cash. Two things worth keeping as dry-run
candidates, not replacements: R1 (a different leg per account — fewer "nobody paid" years) and A2 (funded only after a VIX fall — better
in 2025-26, slower before). Neither clears its zero-edge control by enough to call it edge.
