# Three legs on one account: conflicts, resolution rule, account guard (pre-registered 2026-11-10)

Founder: "test all" (round 3: legs trading against each other on one Rithmic account; the shared guard's loss level).
Program: research/programs/leg_conflict_guard.py → out/leg_conflict_guard.txt. Written BEFORE the run; never edited after (dated
addenda only).

## Data and engine
Same as research/programs/launch_real_limits.py (MODE=path, FLAGS_CSV=flags_abkcfg_trades.csv): the three ABK legs from
abk_monthly.py — A flags (the deployed config's own replayed trades), W weak-day long (09:30 → 15:55), K cascade (0.2/0.35 ATR,
stop 0.25 ATR, target 0.75 ATR, flat 15:55) — gross points scaled to today's ATR, $5/contract unscaled, $2/pt MNQ.
Accounts and rules as in launch_real_limits: Lucid Flex 50K at 3/1/3 MNQ (variant 4 rules), ETF EOD 50K at 2/1/2 MNQ (variant 3,
ETF's real EOD rules). Combo = both accounts, months paid = union. Periods 2010-19 / 2020-26 / 2025-26.
Each trade is rebuilt with its entry minute, exit minute and minute-by-minute adverse path (long: bar low, short: bar high; flags never
beyond their stop; closed trades at their result), exactly as abk_monthly_firms.leg_paths; a trade's $5 cost is charged from its
entry minute. Check: with no rule and no guard the daily closed P&L must equal the engine's books[c] exactly.

## (1) Conflict frequency
From the trade lists: days (per year) on which two DIFFERENT legs are open at the same minute on OPPOSITE sides; minutes of opposite
overlap; days with a same-side overlap and the largest stacked size (MNQ, at each account's sizes) vs the plan's contract limit
(Lucid Flex 50K 4 minis = 40 MNQ; ETF EOD 50K 5 minis = 50 MNQ as modelled).

## (2) Resolution rules (fixed)
Trades processed in entry order (ties: weak-day, flags, cascade).
- R0 as-is: separate books, every trade taken (the current sim; NOT what a single Rithmic account does).
- R1 opposite-while-open skipped: an entry is skipped if any accepted trade of another leg is open at that minute on the opposite
  side; same-side entries allowed. A skipped flag is not replaced by a later flag (conservative).
- R2 side locked for the day: once any trade has been accepted today, entries on the opposite side are skipped for the rest of the
  day (even after the first trade is flat).
- R3 broker nets: the account holds the net position; each leg's stop / target still fires at its own price, so the account's P&L is
  the sum of the legs' P&L with the same fills and costs (no change vs R0 in this model); reported for completeness, with the
  execution risk (orders working against a netted position) stated, not modelled.

## (3) Account guard (on the combined minute path, all legs, closed + open, including costs of entered trades)
At the first minute the day's combined P&L ≤ −G: everything is flattened at that minute's (adverse) value and no further entries are
taken that day. G = 600 / 800 / 1,000 / 1,200 / 1,500, and none. Applied on R0, and repeated on the adopted rule from (2) if it is
not R0. Reference: the per-leg flattens deployed today (launch_real_limits variants 2/4 + ETF 3).

## Metrics and PASS
Per account and for the combo: % months with a payout, payouts/yr, blowups/yr, net $/yr (payouts − eval/activation fees), longest
gap (months). A rule / guard level is ADOPTED for the combo if its % months paid is the best or within 2 pp of the best in all three
periods AND its net $/yr is ≥ 90 % of the best net in each period (best = among the candidates of that question). If several pass,
the most conservative one (R2 over R1 over R0; the tightest guard) is recommended. Candidates in (2) exclude R3 (identical to R0 by
construction). 5 + 1 guard levels × 2 rules and 3 rules: ~15 comparisons — differences of 1-2 pp are noise.

## ADDENDUM 2026-11-10 (written BEFORE the run; the text above is unchanged)
The executor's existing `multi` mode holds ONE position at a time across modes, which none of R0-R3 is. Added rules:
- **R4** one position at a time: a leg's entry is skipped whenever any accepted leg is in a position (entry minute ≤ t < exit
  minute), same side or opposite; first signal wins; same-minute ties in the existing order (weak-day, flags, cascade).
- **R5** = R4 with same-side signals also skipped — identical to R4 by definition (R4 already skips every signal while in a
  position); reported as a check only.
- **R6** = R4 with same-minute priority flags > cascade > weak-day.
Same accounts (Lucid Flex 50K 3/1/3, ETF EOD 50K 2/1/2, real rules), no account guard, metrics and periods as above, next to R0;
plus trades skipped per leg per year under R4. No PASS test: this measures the cost of running the book through `multi` as it is.
Program research/programs/leg_conflict_guard_r4.py → out/leg_conflict_guard_r4.txt.
