# 2026-11-06 — Grid entries on every strategy (written before the run)

Founder: "can we grid everything?" (after the flag grid failed, 2026-11-06_flag_grid.md). The four strategies the account plans use, from
their walk-forward trade files (final_audit_accounts.py legs): cascade (so_cascade__full), weak-day long (weak_day_long__full), the 10:00
pair (pdm_mom + pdm_gap, 1R take), gap-or-retest (hw_gap_or_retest_rr075_s1__full). Read-only; research/programs/grid_everything.py.
Grid leg = a LIMIT k × stop distance better than the original entry, same stop and same exit. It fills iff the trade's MAE reached it
(−mae ≥ k × stop); a filled leg earns the trade's gross + k × stop (every exit — stop, target, time — is a price that does not depend on
the entry); unfilled = 0. Cost per leg pro rata (1.0 pt per full contract, + the 0.5 pt stop slippage on stopped trades, as the account
model). $ at today's ATR (final_audit_accounts convention).
H1 1/2 at the entry + 1/2 limit at 0.25 R better.   H2 1/2 + 1/2 at 0.5 R.   H3 1/3 entry + 1/3 at 0.25 R + 1/3 at 0.5 R.
PASS (each strategy × grid, 12 tests → p ≤ 0.0042): net $ per session vs the single entry > 0 in BOTH 2019-22 and 2023-26, paired session
bootstrap p ≤ 0.0042 on 2019-26. Passers go to the account models (Lucid Flex lineup, Lucid Pro funded) before anything changes.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/grid_everything.py → out/grid_everything.txt). **All FAIL; nothing goes to the account models.**
Net $ per trade-day vs the single entry, 2019-22 / 2023-26:
- cascade: H1 −4.2 / −6.9, H2 −13.3 / −10.9, H3 −11.6 / −11.8 (limits fill 71-85 % — mostly on trades that then lose).
- 10:00 pair: H1 −4.4 / +0.5, H2 −2.8 / +3.3, H3 −4.7 / +2.6 (p ≥ 0.50).
- gap-or-retest: H1 −2.2 / −3.1, H2 −1.5 / −8.6, H3 −2.4 / −7.8.
- weak-day long: NOT TESTABLE as registered — it has no stop (stop_pts 0), so "k × stop" is undefined and the limit never fills; the
  rows only show half the size. A points-based grid for it would be a new registration.
