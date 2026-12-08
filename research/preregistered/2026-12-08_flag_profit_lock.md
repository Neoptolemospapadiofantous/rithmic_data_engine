# Flags: lock in profit after a large run — pre-registered 2026-12-08 10:35 ET, before any run

Founder 2026-12-08: "today it says -1R but if we could have taken the 3k which I did this should be good".
Today's flag (09:42 long 26680.75, stop 26649.75, R 31): the dry books ran to +140.75 points (4.5 R) and were stopped at −45.5.
Already closed (not re-run): trails that follow price from the start (structure, ATR, 0.5 R), break-even at 1 R, fixed 1 R / 2 R
targets, partial exits. New here: the stop does NOTHING until the trade has already run several R, then jumps once to lock a part.

Flags: the full research list (flags_abkcfg_trades.csv, 2010-2026), walked on the 1-minute NQ cache. Baseline = the rule as it is
(stop, the flag's own target, flat 15:55), re-walked by the same code; its agreement with the list's own results is printed.
Walk: the entry minute counts for the stop only; in later bars a gap through the stop fills at the open, the stop is checked before
the target and before the run is updated; a moved stop takes effect from the next bar. Cost 0.5 pt a trade + 0.25 on a stop exit.

## Reads (3)
- L31: once the run reaches 3 R, the stop moves to entry + 1 R.
- L42: once the run reaches 4 R, the stop moves to entry + 2 R.
- L21: once the run reaches 2 R, the stop moves to entry + 0.5 R.

## A read PASSES only if ALL hold
- mean net points a flag above the baseline in 2010-19 AND in 2020-26;
- paired t of (variant − baseline) per flag ≥ 2.5 over all flags (Bonferroni over the 3 reads);
- on the live-filtered flags since 2020 (risk ≤ 40, small gap, not expiry week, not Fed days, entries ≤ 11:00), the Lucid Pro 50K
  evaluation pass rate at 2 NQ, 1 tick, is not below the baseline's.
Printed, not judged: share of flags changed, flags that ran ≥ 3 R and still closed ≤ 0 under the baseline, win rate, worst give-back.

VERDICT: PASS n of 3 / FAIL. Program research/programs/flag_profit_lock.py → out/flag_profit_lock.txt.
