# Swap cascade + weak-day long for the gap retest in the funded book (pre-registered 2026-11-27, before the run)

Founder 2026-11-27: "we want 2k drawdown and as fast payouts … more profit factor … and less drawdown" → "test the gap retest swap".

## Seen before this file (the reason it needs a test)
A diagnostic today on 2020-01 → 2026-11-05, each book sized on its OWN past drawdown: per 1 micro, yearly profit ÷ largest drawdown was
gap retest 1.15, ES gap retest 1.23, cascade 0.75, weak-day long 0.76; books at a $2,000 drawdown earned $482-494 a month with the swap vs
$386 for the current four. That window is therefore NOT a clean test. **2011-08 → 2019-12 has not been looked at for these books.**

## Books (1 micro of each leg; MNQ $2 a point, MES $5 a point)
- **BASE** — flags + 10:00 hold + cascade + weak-day long (the book that passed `2026-11-27_pass_big_fund_small`).
- **S1** — flags + 10:00 hold + gap retest.
- **S2** — flags + 10:00 hold + gap retest + ES gap retest.
Lists: flags_abkcfg_trades_filled.csv, hold_m1_1000, so_cascade__full, weak_day_long__full, gap_or_retest__full, es_gap_or_retest__full
(walk-forward lists, unchanged). Cost $5 a contract on NQ (0.25 pt) and ES (0.10 pt). Slippage S1 (verdict): 1 tick on every entry and
every stop exit — flags −0.25 pt (−0.50 on a stop exit), every other leg −0.50 pt a trade (ES tick = 0.25 pt). S2 = double.

## Reads
**U — unseen period 2011-08-05 → 2019-12-31**, daily closed result of each book at 1 micro a leg: yearly profit, largest drawdown, their
ratio, share of winning days, positive years out of 9.
**P — the Lucid Pro 50K pipeline** as in `2026-11-27_fastest_first_payout` (one account at a time, evaluation on the NY flags at 2 NQ, no
money limit, 12 months per start, every session 2021-11-26 → 2025-11-05; funded = the book at 1 micro a leg, and printed at 2 micros a leg).
**D — largest daily-closed drawdown 2020-01 → 2026-11-05** at 1 micro a leg.

## Verdict per swap (S1, S2) — BETTER needs all, else NOT BETTER
1. U: yearly profit ÷ largest drawdown > BASE's, and yearly profit > 0.
2. P at 1 tick, 1 micro a leg: first cash within 6 months ≥ BASE's + 5 points AND median months to first cash ≤ BASE's.
3. P by era (starts → 2023-12-31; 2024-01-01 →): first cash within 6 months ≥ BASE's in both.
4. D: largest drawdown ≤ BASE's.
5. P at 2 ticks: first cash within 6 months ≥ BASE's.
Two cells; a single BETTER is reported as 1 of 2. Not tested here: the trail + path-gate version of the gap retest (no trade list on
disk in this format), intraday overlap of the legs, and that flags and the gap retest both trade the gap side (daily correlation +0.38).

Program research/programs/gap_retest_swap.py → out/gap_retest_swap.txt. One run (SMOKE=1: counts only). No rule or config change after.
