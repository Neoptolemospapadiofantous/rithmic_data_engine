# 2026-11-06 — A+ flags only, 1 NQ (written before the run)

Founder: "what about A+ set ups only 1 NQ". A+ = the top 20 % of gap-side flags by a model fitted only on earlier years
(2026-11-06_flag_matrix.md, expanding window):
P1 = grade A of the 20-feature per-chart ridge (M2).
P2 = the 162-cell matrix's best cells: a flag whose cell's shrunk prior R per trade (M1 score) is ≥ the 80th percentile of the M1
     scores of all flags graded in earlier years (cut refreshed each year from earlier years only).
Read-only; research/programs/flag_aplus_1nq.py (account machinery = flag_matrix_account.py).
Trade level: R per trade A+ vs the other flags, 2019-22 and 2023-26.
Account (Lucid Flex 50K, 50 % add-on, DLL on, fee $90.20; 2019-24 / 2025-26 windows; edge 50 % and 0 %), 1 NQ per flag, flags alone
and in M · M · C · F, vs (a) every flag at 1 NQ and (b) every flag at $130 risk sizing (the current best).
Adopted as a paper candidate only if, at 50 % edge, P(never paid) is ≥ 3 points lower than BOTH (a) and (b) in BOTH periods, P(paid ≤ 6
months) not lower, and the zero-edge rows do not show the same gain.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_aplus_1nq.py → out/flag_aplus_1nq.txt). **Both FAIL the account rule.**
Trade level (R per trade, A+ vs the other flags): P1 ridge grade A +0.71 vs +0.37 (2019-22), −0.01 vs +0.41 (2023-26) — not stable.
P2 best matrix cells +0.63 vs +0.38 (2019-22), +0.84 vs +0.14 (2023-26) — better in BOTH eras (descriptive; not a registered pass
criterion). A+ is 18 (P1) / 24 (P2) flags a year against 89.
Account at 50 % edge, P(never paid) 2019-24 / 2025-26: flags alone — every A+ variant 100 / 100 % (too few trades to reach the target);
in M · M · C · F — P2 10 / 27 %, P1 13 / 27 %, every flag 1 NQ 13 / 27 %, every flag $130 risk 6 / 27 % (the current best stays best).
P2 at 1 NQ beats every flag at 1 NQ in 2019-24 (10 vs 13 %), not in 2025-26, and loses to $130 risk sizing.
