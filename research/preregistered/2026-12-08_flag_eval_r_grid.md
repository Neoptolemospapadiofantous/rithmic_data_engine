# Evaluation pass rate by flag target (R) × size — a grid, pre-registered 2026-12-08 13:05 ET, before any run

Founder 2026-12-08: "lets do a grid/matrix tests for the R and passing the eval on each flag".
This is a MAP (27 cells), not 27 tests: reading the best cell off a grid is selection. Decision rule fixed here.

Flags: the live-filtered list since 2020-01-02 (risk ≤ 40 pts, small-gap days, not expiry week, not Fed days, entries ≤ 11:00,
≤ 2 a day), each walked on the 1-minute NQ cache (entry minute = stop only; stop before target inside a bar).
Account: Lucid Pro 50K evaluation from zero — target $3,000, $2,000 end-of-day trailing loss limit locking at +$100, the bot's day
stop $1,200, 120 sessions, every session since 2020 as a start. Cost $5.76 a contract + 1 tick on the entry and 1 on a stop exit
(2 ticks as the stress).
The PASS EXIT is on in every cell, as in the live bot: the trade is closed at the price where the remaining dollars are reached.

## Grid
- Rows (the flag's target): 1 R, 1.5 R, 2 R, 2.5 R, 3 R, 4 R, 6 R, RULE (the flag's own pole target = live), NONE (pass exit only,
  otherwise flat 15:55).
- Columns (size): 1 NQ, 2 NQ, 3 NQ.
- Per cell: pass %, fail %, unfinished %, median sessions to pass, evaluations needed per pass; pass % in 2020-22 and 2023-26.

## Decision rule
Live = RULE at 2 NQ. A cell is called BETTER only if its pass rate is at least 5 points above live overall AND in both eras at 1 tick,
not below live at 2 ticks, AND at least one neighbouring cell (next row, same size) is also ≥ 3 points above live — a lone peak is
noise. Otherwise: FAIL — no cell is better, keep live.

VERDICT: PASS n cells / FAIL. Program research/programs/flag_eval_r_grid.py → out/flag_eval_r_grid.txt.
