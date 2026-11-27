# 2026-11-06 — Fewer, better flags on the account: the 162-cell matrix (M1) on the Lucid Flex 50K (written before the run)

Founder: "throws away some money for better accuracy". 2026-11-06_flag_matrix.md M1 keeps ~55 % of gap-side flags at a higher R per
trade but less R per session. Does that help a prop account? Read-only; research/programs/flag_matrix_account.py, the battery-6 account
machinery unchanged (account_per_strategy.account; 50 % add-on, DLL on, fee $90.20; risk-sized $130, 1-10 MNQ; 2019-24 and 2025-26
windows; edge kept 50 % and 0 %). Trades: out/flag_battery2/base_feat.csv; M1 = only those with M1 = 1 in out/flag_matrix_m1_kept.csv
(trades before 2015 or without every feature are not in the account windows anyway).
Plans: flags ALONE, and the lineup M · M · C · F (F = flags).
Adopted as a paper candidate only if, at 50 % edge, P(never paid) is ≥ 3 points lower in BOTH periods, P(paid ≤ 6 months) not lower,
and the zero-edge rows do not show the same gain.

Amendment (founder: "and test with 1 NQ as well", written before that run): both variants also at a FIXED 1 NQ per flag (= 10 MNQ
in $, cost 1.36 pts × $20 per round trip, the same per-point model), same plans, same decision rule.

## Results
(appended after the run)
Run 1 (risk-sized $130, out/flag_matrix_account.txt): **FAIL — filtering makes the account WORSE.** At 50 % edge, P(never paid)
2019-24 / 2025-26: flags alone 75 / 100 % → 94 / 100 %; in M · M · C · F 6 / 27 % → 12 / 27 %; paid ≤ 6 months 65 → 63 % (2019-24),
73 → 73 %. Fewer trades = fewer chances to reach the target; the losing days it avoids do not make up for that.
Run 2 (fixed 1 NQ, out/flag_matrix_account_1nq.txt): **FAIL** (better in 2019-24 only, not both periods). At 50 % edge, P(never paid)
2019-24 / 2025-26: flags alone every flag 99 / 100 % vs matrix-kept 92 / 100 %; in M · M · C · F 13 / 27 % vs 10 / 27 %. 1 NQ itself is
WORSE than risk-sized $130: lineup never-paid 13 % at 1 NQ vs 6 % risk-sized (2019-24); flags alone at 1 NQ almost always blow the
eval (median net −$361 = four fees). With 1 NQ the matrix's fewer trades help a little — the trailing drawdown, not missed targets, is
then the binding limit — but not in 2025-26.
