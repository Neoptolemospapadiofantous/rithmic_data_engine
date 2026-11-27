# 2026-11-05 — Combine what we have: lineups × the earnings skip × the better flag exit (written before the run)

Founder: "validate everything. try to combine ideas to see if we are missing something and tonight after work we run this."
Read-only; research/programs/lineup_combos.py. One bounded grid on the audited Lucid Flex 50K model (final_audit_accounts.py
'lucid50' via account_per_strategy.account: ≤ 4 purchases a slot, slots staggered 5 sessions, funded = gap retest 0.75 R 2 MNQ unless
stated), 2019-24 (every 10th session, 252-session horizon) and 2025-26 (every 5th, 126), edge kept 50 % and 0 % (control).

## Ingredients (all already built and tested separately)
- M = Book M (first signal of the day: 10:00 pair / strong-open cascade / weak-day long, 3 MNQ); C = cascade only; W = weak-day only.
- F = gap-side flags $130 risk, measured move (arm D, out/flag_exit_series/s_wick_t_1_x_0.csv).
- F+ = gap-side flags $130, target 1.25 × pole AND no flag on earnings sessions (arm E's rule; s_wick_t_1.25_x_0.csv).
- E = the earnings skip (inputs_earnings/earnings_sessions_engine_rule.txt) applied to a whole slot: no trade of ANY leg that session.
  New question: the skip was found on flags only; does standing aside on earnings mornings also help Book M / cascade / gap retest?

## Lineups (4 accounts unless stated)
 L0  M · M · C · F            (the current best, reference)
 L1  M · M · C · F+
 L2  M+E · M+E · C+E · F+     (earnings skip on every slot, evaluation and funded)
 L3  M · M · W · F+
 L4  M · C · W · F+           (one slot per strategy family)
 L5  M · M · M · M            (the plan's base)
 L6  M · M · C · C
 L7  2 accounts: M · F+
 Added before the run (founder, same message thread: "the plan must be that we have the highest probability of getting a payout. and I
 will run locally an account myself for flags") — bot lineups WITHOUT a flags slot:
 L8  M · M · C · W
 L9  M+E · M+E · M+E · M+E
 L10 M+E · M+E · C+E · W+E
## Objective (founder): the HIGHEST PROBABILITY OF A PAYOUT, not the fastest. Primary metric = P(never paid in the horizon) (lower is
better), then P(paid ≤ 6 months) for 2019-24; ranking at 50 % edge.
## Decision (fixed now)
Recommended bot lineup = the one with the lowest P(never) at 50 % edge, averaged over the two periods; it replaces L0 only if its
P(never) is ≥ 3 points lower in BOTH periods and its P(paid ≤ 6 months, 2019-24) is not lower, and the same
change at ZERO edge does not show a gain of the same size (else it is a mechanical, not an edge, effect). The earnings skip on non-flag
legs (L2 vs L1) is adopted only by the same rule. Everything else is reported, not acted on.
Per-trade check, descriptive: net R / $ per trade of M, C, W, gap retest on earnings vs other sessions (2010-26).

## Results
(appended after the run)
Run 2026-11-05 as written (research/programs/lineup_combos.py → out/lineup_combos.txt; 2019-24 153 starts, 2025-26 36 starts).
At 50 % edge, P(never) 2019-24 / 2025-26: L0 6 / 22 · L1 9 / 22 · L2 10 / 14 · L3 12 / 22 · L4 9 / 22 · L5 16 / 25 · L6 10 / 19 ·
L7 22 / 22 · L8 9 / 22 · L9 31 / 25 · L10 13 / 14. P(paid ≤ 6 mo, 2019-24): L8 69 %, L4 67 %, L0 65 %, L6 65 %, L1 63 %, L5 63 %.
**Decision by the rule: L0 stays** — no lineup has P(never) ≥ 3 points lower in BOTH periods (L2 / L10 are better in 2025-26 only,
worse in 2019-24; 36 starts in 2025-26). The earnings skip on every leg is NOT adopted (L9 M+E ×4 is the worst lineup).
Without a flags slot (the founder trades flags himself): L8 M · M · C · W and L6 M · M · C · C are the best — never 9 / 22 and
10 / 19, ≤ 6 mo 69 % and 65 % (2019-24) — about the same as L0; L5 (Book M ×4) is clearly worse (16 / 25): mixing families matters.
Zero-edge control: the same lineups still get paid ≤ 6 mo 41-48 % (2019-24) with no edge at all — a large part of any lineup's
payout probability is the account rules plus luck, not the strategies.
Descriptive (not acted on, would need its own pre-registration): per trade on earnings sessions vs others ($ per MNQ, 2010-26):
pair +31.1 vs +9.2 (n 88), cascade +19.1 vs +9.2 (n 254), weak-day −16.8 vs +35.2 (n 80), gap retest −5.6 vs +13.4 (n 114) —
momentum legs do BETTER on earnings mornings, the fade/retest legs worse, like the flags. A per-leg skip is a hypothesis, not a result.
