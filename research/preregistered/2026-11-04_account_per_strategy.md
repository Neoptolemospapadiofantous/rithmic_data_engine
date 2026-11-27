# 2026-11-04 — One account per strategy, on the audited model (written before the run)

Founder: "one account for each strategy" (after "3 months to get a payout is rough"). The L3 / R1 idea of 2026-11-04 morning, re-run on
the audited account model (final_audit_accounts.py lucid50: Lucid Flex 50K published rules + 50 % consistency add-on, real session
clock, ≤ 4 purchases per account, $45.15 fee) because the morning runs used the 20 %-fast trade-day clock. Read-only;
research/programs/account_per_strategy.py.

## Lineups (4 accounts, 5 sessions apart; evaluation at 3 MNQ, flags at $130 per flag)
- M×4: Book M on all four (benchmark; the plan).
- S4: one strategy per account — 10:00 pair · strong-open cascade · weak-day long · gap retest 0.75 R (as an evaluation strategy).
- S4F: pair · cascade · weak-day long · flags.
- Each lineup with the funded account trading (a) the plan's gap retest 2 MNQ, (b) its OWN evaluation strategy at 2 MNQ ($130 flags).

## Reads (2019-24 starts every 10 sessions, 2025-26 every 5; 12 months; half edge and zero edge)
P(≥ 1 account paid ≤ 3 / ≤ 6 months), P(none paid), median months to the first payout (first account paid), median net $.

## Decision
A lineup replaces M×4 if at half edge it raises P(paid ≤ 3 months) by ≥ 5 points or cuts the median first payout by ≥ 0.5 month
without raising P(none), in 2019-24 AND 2025-26, and the gain over M×4 is larger than at zero edge.

## Results
(appended after the run)
Run 2026-11-04 ~16:45 ET as written (out/account_per_strategy.txt). Half edge, P(≥ 1 paid ≤ 3 mo) / ≤ 6 mo / none / median first payout:
2019-24: M×4 29 / 63 / 16 % / 3.7 mo; S4 (funded gap retest) 22 / 58 / 8 % / 4.5; S4F (pair/cascade/weak/flags, funded gap retest)
25 / 60 / 7 % / 4.3; own-strategy funded 15 / 49-50 / 19-22 % / 5.0. 2025-26: M×4 44 / 75 / 25 % / 2.7; S4 44 / 67 / 33 %; S4F 44 / 69 /
31 %; own funded 44 / 53 / 47 %. Zero edge: S4 / S4F also cut "none" (46 → 32 / 25 %) in 2019-24.
**Verdict: does not replace M×4.** One strategy per account halves the chance that NO account ever pays in 2019-24 (16 → 7-8 %), but
the first payout comes ~0.6-0.8 month LATER (each account trades one leg, so fewer days count), the median net is lower, and the
zero-edge control gets most of the "none" drop (diversification of four different trades, not edge). 2025-26: no better on speed,
more "none". Funded on the account's own strategy is worse everywhere — the gap retest stays the funded leg.

## Amendment (before its run) — the middle option
Founder: "sure test". MIX: Book M · Book M · strong-open cascade · flags (accounts in that order, 5 sessions apart), funded = gap retest
2 MNQ, same model and reads; decided by the same rule against M×4. Second, also fixed now: MIX2 Book M · Book M · weak-day · flags.
Amendment run 2026-11-04 ~16:55 ET. Half edge, P(≥ 1 paid ≤ 3 mo) / ≤ 6 mo / none / median first payout / median net:
2019-24: M×4 29 / 63 / 16 % / 3.7 mo / +$1,204; MIX (M·M·cascade·flags) 31 / 67 / 7 % / 3.8 / +$1,167; MIX2 (M·M·weak·flags) 31 / 65 /
13 % / 3.7 / +$1,135. 2025-26: M×4 44 / 75 / 25 % / 2.7 / +$1,163; MIX 50 / 78 / 22 % / 2.7 / +$1,356; MIX2 44 / 78 / 22 % / 2.7 / +$1,394.
Zero edge 2019-24: MIX none 29 % vs M×4 46 % (most of the "none" drop is diversification).
**Verdict by the rule: not FASTER** (≤ 3 months +2 points in 2019-24, < 5; speed unchanged). But MIX is no worse than M×4 on any read
in either period and cuts "nobody paid" 16 → 7 % (2019-24) — same speed, less chance of nothing. Recommended lineup for 4 accounts:
Book M · Book M · cascade · flags, funded = gap retest 2 MNQ (the founder's call).
