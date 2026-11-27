# 2026-11-06 — Lucid Flex 50K checkout decision table (written before the run)

Question: which Lucid Flex 50K checkout options (consistency add-on, daily loss limit, fee) and how many bot accounts give the
highest probability of a payout per dollar spent? Read-only; research/programs/lucid_checkout_table.py →
out/lucid_checkout_table.txt.

**This is a DECISION TABLE, not a strategy search.** No new strategy, no new leg, no parameter tuning: every leg, size, cost,
haircut and the account loop are exactly those of the audited model (final_audit_accounts.py + account_per_strategy.account +
lineup_combos.py lineups). The ONLY things varied are the checkout options below and the lineup. The account loop is copied with
fee / consistency / min-days / DLL as arguments, and the script first checks that, at the defaults (lucid50, fee $45.15), it
reproduces account_per_strategy.account event-for-event on every start (aborts otherwise).

## Grid (fixed now)
- Consistency: 50 % add-on (2-day minimum, = RULES['lucid50']) vs 40 % standard (3-day minimum, = RULES['lucid40']).
- DLL: on ($1,200 soft, the model's existing treatment) vs off.
- Fee per purchase: $90.20 with DLL / $105.20 without (third-party quote, UNCONFIRMED; list $146), and the old $45.15 for reference.
  The fee changes only the $ columns, never the account paths.
- Lineups (bot accounts; the founder trades flags on his own separate account, not modelled):
  1 = M; 2 = M · C; L8 = M · M · C · W; L6 = M · M · C · C; L0 = M · M · C · F (reference only — has a flags slot).
  M = Book M (3 MNQ evaluation), C = cascade, W = weak-day, F = gap-side flags $130; funded = gap retest 0.75 R 2 MNQ on every slot.
- Edge kept 50 % (house haircut) and 0 % (zero-edge control: each leg's per-year mean removed).
- Periods: 2019-24 (every 10th session, 252-session horizon) and 2025-26 (every 5th, 126-session horizon) RESTRICTED to windows
  whose start + 25 + horizon ends on or before 2026-03-05 — the funded leg (gap retest) has no data after that date, so later
  windows would be biased toward "never paid". The 2025-26 sample is therefore small (~30 starts) and is descriptive only.

## Metrics (per lineup × option × edge × period)
P(any payout ≤ 3 months), P(≤ 6 months), P(never in the horizon), median month of the first payout (paid starts only),
net $ after ALL fees (90 % payouts minus every purchase, ≤ 4 purchases per slot): median, mean, worst decile (10th percentile);
mean $ spent on fees; payout probability per $100 spent = P(paid in horizon) / (mean fees / 100).
Luck share = P(paid in horizon) at 0 % edge ÷ the same at 50 % edge.

## Decision rule (fixed now)
Recommended checkout = the option set with the highest P(paid in horizon) per $100 of fees at 50 % edge in 2019-24 at the
probable real fees ($90.20 / $105.20); 2025-26 must not reverse the ranking by more than its sampling noise (~±9 points at n≈30)
for the recommendation to be stated without a caveat. Recommended account count = the lineup with the highest P(paid) per $100 at
that option set, unless a larger lineup has ≥ 5 points lower P(never) in 2019-24 — then both are reported and the trade-off stated.
Any option effect that is as large at 0 % edge as at 50 % is a mechanical (rule) effect, labelled as such, not an edge effect.

## Results
(appended after the run)
Run 2026-11-06 as written (out/lucid_checkout_table.txt; self-check passed: the parameterised loop equals
account_per_strategy.account event-for-event at lucid50 / $45.15). 2019-24: 153 starts, 12-month horizon. 2025-26 truncated: 30
starts 2025-01-02 … 2025-07-30, 6-month horizon, last window ends 2026-01-28.

At 50 % edge, 2019-24, real fees (P paid ≤3 mo / ≤6 mo / never · median net · worst-decile net · P(paid) per $100 of fees):
- 1 M      50 %+DLL 24/52/30 % · +$113 · −$361 · 19.4   | 40 %+DLL 12/38/46 % · +$94 · 15.2
- 2 M·C    50 %+DLL 29/61/16 % · +$278 · −$722 · 11.7   | 40 %+DLL 22/54/24 % · −$119 · 10.6
- L8       50 %+DLL 30/69/ 9 % · +$472 · −$975 ·  6.3   | 50 % noDLL 31/67/9 % · +$231 · 5.5
- L6       50 %+DLL 29/65/10 % · +$548 · −$1,443 · 6.3
- L0 (ref) 50 %+DLL 29/65/ 6 % · +$361 · −$879 · 7.3
Decision by the fixed rule: checkout = 50 % add-on + DLL on ($90.20) — highest P(paid)/$100 for every lineup in 2019-24, not
reversed in 2025-26 (there 50 % = 40 % for 2+ accounts). Lineup: 1 account has the highest P(paid)/$100 (mechanical: payout
probability saturates as slots are added), but the 4-account lineups have ≥ 5 points lower P(never) (9-10 % vs 30 %), so both are
reported: 1 account = best per dollar, L8/L6 = highest probability; L8 vs L6 is inside noise.
Luck share (P(paid) at 0 % edge ÷ at 50 %, 2019-24, 50 %+DLL): 1 M 0.54, M·C 0.70, L8 0.78, L6 0.74, L0 0.77. Most of the payout
probability of a multi-account lineup is present with NO edge. DLL off raises zero-edge P(paid) (more variance) — a mechanical
effect, not edge. At zero edge, median net after real fees is negative for every lineup (L8 −$856, 2019-24).
