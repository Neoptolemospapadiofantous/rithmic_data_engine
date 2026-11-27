# Add the ES 10:00 hold (and more NQ 10:00 weight) to the funded book (pre-registered 2026-11-27, before the run)

Founder 2026-11-27: "test the ES 10:00 trade in the funded book".
Seen before this file: the ES 10:00 hold passes edge_lab on its own (out/hold_es_edge_lab: 386 trades, +3.09 pts, PF 1.73; eras +0.31 / +4.79 /
+4.98 pts) and, per 1 micro 2020-26, the NQ 10:00 hold has the best profit per drawdown of our legs (2.51). Neither has been put in the
funded book or through the pipeline.

## Books (micros; MNQ $2 a point, MES $5 a point)
- **BASE** — flags 1 + NQ 10:00 hold 1 + cascade 1 + weak-day long 1 (the book of `2026-11-27_pass_big_fund_small`).
- **E1** — BASE + ES 10:00 hold 1 MES.
- **E2** — BASE with the NQ 10:00 hold at 2 MNQ.
- **E3** — BASE with the NQ 10:00 hold at 2 MNQ + ES 10:00 hold 1 MES.
Lists as in `2026-11-27_gap_retest_swap` plus out/hold_es_edge_lab/reports/hold_es.wf_trades.csv. Cost $5 a contract (NQ 0.25 pt, ES 0.10 pt).
Slippage S1 (verdict): 1 tick on every entry and stop exit — flags −0.25 pt (−0.50 on a stop exit), every other leg −0.50 pt a trade. S2 = double.

## Reads
P — the Lucid Pro 50K pipeline of `2026-11-27_gap_retest_swap` (one account at a time, evaluation on the NY flags at 2 NQ, no money limit, 12
months per start, starts 2021-11-26 → 2025-11-05, fee $103.20). D — daily closed result of each book: yearly profit ÷ largest drawdown,
2011-08 → 2019 and 2020 → 2026-11-05.

## Verdict per book (E1, E2, E3) — BETTER needs all, else NOT BETTER
1. P, 1 tick: first cash within 6 months ≥ BASE's + 5 points AND median months to first cash ≤ BASE's.
2. P by era (starts → 2023-12-31; 2024-01-01 →): first cash within 6 months ≥ BASE's in both.
3. D: yearly profit ÷ largest drawdown ≥ BASE's in BOTH periods.
4. P, 1 tick: mean 12-month net ≥ BASE's AND share of starts ending below zero ≤ BASE's + 2 points.
5. P, 2 ticks: first cash within 6 months ≥ BASE's.
Three cells; a single BETTER is reported as 1 of 3. Not modelled: overlap inside the day (the NQ and ES 10:00 trades fire on the same
signal days and move together — the daily closed result includes that, the intraday open loss does not).

Program research/programs/es_hold_in_funded_book.py → out/es_hold_in_funded_book.txt. One run (SMOKE=1: counts only).
