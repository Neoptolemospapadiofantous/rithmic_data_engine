# 2026-11-04 — Wick flags on rotating prop accounts (written before the run)

Founder: "lets test the rotating example on this" (the multi-account rotation tested on Book M today, now with the flags). Read-only.
Program research/programs/flag_rotation.py. Account model = research/programs/final_audit_accounts.py (the audited fresh simulator):
Lucid Flex 50K, Lucid's published rules WITH the 50 % consistency add-on (lucid50: $3,000 target, $2,000 EOD MLL locking at $50,100,
2-day minimum, DLL $1,200 soft, funded 5 days ≥ $150, 50 % ≤ $2,000, ≥ $500, 90 %, ≤ 5 payouts), $45.15 fee, ≤ 4 purchases per
account slot, REAL session clock (21 sessions = a month).

## Trades
The bot as configured (arm A rules; research/programs/wick_flag_replay.cpp over the NQ cache 2010-26, green stop, one position at a
time, ≤ 5, 09:45-11:00). Each trade at today's size: gross R = pts ÷ stop; stop today = stop × 307 ÷ that day's ATR (edge_lab ATR);
contracts = round($risk ÷ (stop today × $2)), ≥ 1 (MNQ); net $ = (gross R × stop today − 1.36 − 0.5 on stops) × $2 × contracts.
Intraday dip: every trade is assumed to touch −1 R (+ cost) before it resolves (conservative). Half-edge shrink = subtract half the
year's mean net $ per trade (same convention as every account sim); zero-edge control = subtract all of it.

## Schemes (4 accounts, started 5 sessions apart; the founder's "4 accounts")
- F0 SAME: every account takes every flag.
- F1 ROUND ROBIN BY FLAG: flag k of the stream goes to account k mod 4 only (only to an account still alive in that phase).
- F2 ROTATE ON A WIN: one account trades until it closes a green day, then the next alive account takes over.
- F3 ROTATE BY DAY: session n's flags go to account n mod 4.
Each at $130 risk per flag (arm B) and $260 (the evaluation sized up; funded stays $130). Benchmark: Book M, 4 accounts, same model.

## Reads (2019-24 starts every 10 sessions, 2025-26 every 5, 12-month horizon)
P(≥ 1 account paid ≤ 3 / ≤ 6 months), P(none paid in 12 months), median net $ (payouts − fees), at half edge and zero edge.

## Decision
A flag scheme is worth a plan only if at half edge 2019-24 it beats the Book M benchmark on P(≥ 1 paid ≤ 6 months) by ≥ 10 points
with P(none) not higher, AND beats its own zero-edge control by ≥ 10 points, AND 2025-26 is not worse than the benchmark by > 10
points. Otherwise flags stay a dry run. 8 cells × 2 periods — the 2025-26 read is the honest one.

## Results
(appended after the run)
Run 2026-11-04 ~16:10 ET as written (out/flag_rotation.txt; 2,879 flags on 1,896 flag-days; 2019-24 153 starts, 2025-26 36).
Half edge, 2019-24, P(≥ 1 paid ≤ 6 months) / P(none) / median net: Book M (4 accounts) 63 % / 16 % / +$1,204. Flags: F0 same flags on
all 27 % / 58 % / −$632 ($260 eval: 37 % / 62 % / −$722); F1 round robin 3 % / 76 %; F2 rotate on a green day 0 % / 97 %; F3 rotate by
day 1 % / 95 %; all medians −$316 … −$722. 2025-26: no flag scheme pays anyone (≤ 6 % ≤ 6 months, none 94-100 %); Book M 75 % / 25 %.
Zero-edge control: F0 $130 20 % / 71 % — flags barely beat their own control (+7 points).
**Verdict: FAIL on every cell.** Rotation makes it worse: splitting ~1.5 flags a flag-day over 4 accounts leaves each account a few
flags a week — far too few to make $3,000. Flags cannot carry a prop account, rotated or not; Book M stays the plan.
