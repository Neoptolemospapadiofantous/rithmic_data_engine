# Lucid Pro 50K evaluation — the second flag of the day after the first one's result (pre-registered 2026-11-29, before the run)

Founder: "what is out there that can help us improve the WR of our current set ups. basically remove bad trades" → "yes check and test it"
(the re-entry after a flag stops out). Ledger check before writing: "1st vs 2nd flag" as a feature failed (2026-11-10_flag_skip_filter),
daily stop rules were tested on the loose 3-5m pool only, 2026-10-17_reentry was another strategy. Not tested: the plan's second flag
CONDITIONED ON THE FIRST FLAG'S RESULT, on the Lucid evaluation as now traded.

Program research/programs/lucid_eval_second_flag.py → out/lucid_eval_second_flag.txt. Read-only. It executes
lucid_eval_pass_exit.py's code unchanged (flag list out/flags_abkcfg_trades_filled.csv, minute replay, daily limit inside the trade)
and changes only which flags are taken. Every arm: 2 NQ, skip a stop over 30 pts, exit at the pass (the adopted plan = arm B).

## Arms (3 verdict looks)
- B  the plan: up to 2 flags a day (baseline)
- R1 no second flag after the first one LOST (closed result < 0)
- R2 no second flag after the first one WON (closed result > 0) — the second flag only as a re-entry after a loss
- R3 one flag a day

## Pass (each arm vs B)
Pass rate per evaluation ≥ B + 3 points on MAIN (starts 2021-11-26 → 2025-11-05) AND on RECENT (2025-01-02 → 2026-09-30), and the
median sessions to pass not more than 5 slower than B on MAIN. Adopted only on the founder's word.
Printed without a verdict: the second flag's net points and win rate after a lost / won first flag, 2010-19 / 2020-24 / 2025-26
(full list, stop ≤ 30 pts not applied there), pass rate by start year. No other conditions after this run.

## Results
### Run 2026-11-29 (out/lucid_eval_second_flag.txt)
**FAIL, 0 of 3.** Pass rate MAIN / RECENT: B the plan 54 / 53 % · R1 no second flag after a loss 49 / 51 % (−5 / −2) ·
R2 no second flag after a win 54 / 53 % (0 / 0) · R3 one flag a day 49 / 51 % (−5 / −2). By start year R1 swings: 2023 32 % vs 48 %, 2024 62 % vs 57 %.
Second flag on the full list (net R, no verdict), 2010-19 / 2020-24 / 2025-26: after a LOSS +0.24 / +0.55 / −0.10 R (554 / 354 / 121 trades) vs the
first flag +0.15 / +0.31 / +0.71 R. After a WIN there are only 27 / 8 / 5 second flags (a winner is usually still open), so R2 changes nothing.
On this list 12-17 % of flags close positive after costs; the result comes from the few large winners.
Closed: keep up to 2 flags a day; the re-entry after a stopped flag is worth taking.
