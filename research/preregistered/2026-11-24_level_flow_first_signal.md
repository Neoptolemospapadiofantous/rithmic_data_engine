# Levels + order flow, first signal of the day, tuned on one year — an "Orion-like" build (pre-registered 2026-11-24, before any run)

Founder pasted a seller's backtest ("Vader / Orion": 20 levels and volume nodes, preset order-flow entry rules, a towards-value
direction rule, entries 09:30-10:30 NY, only the day's first signal minute, half off at 0.75 R → break-even → 3 R, avg stop 44.8 NQ
points, rules tuned on year one, +$44,983 / 632 trades / 66.6 % wins / PF 2.01 / max drawdown −$2,088 at $250 risk on MNQ) and
asked: "can we build something like this ourselves. test it". Their exact rules are not published; this is our own build of the same
shape, tuned the way they say they tuned it, and judged only on data the tuning never saw.

Known before the run (ledger): levels as bounce / break points have failed in every earlier form — level probability map (50.0 %
bounce on 99,838 touches), higher-timeframe level bounce (0/16), resting entries at levels (0/48), prior-day POC (0/12), value-area
failed auction (0/12), order flow at range edges and for 5+ trades a day (≈ cost). The expected result is FAIL. What is new here is
the combination: first signal minute only, towards value, per-level selection and an exit with a break-even runner, tuned on one year.

## Data
NQ 1-minute bars with aggressor buy volume, hole-filled cache (edge_lab_filled/cache/NQ.csv, epochs are ET wall clock, no time-zone
conversion). Aggressor volume exists 2023-03-01 → 2026-03-19 and 2026-09-21 → 2026-11-05; only days with it are used.
- PRE     2023-03-01 → 2023-11-05 (never used for tuning)
- TUNE    2023-11-06 → 2024-11-05 (year one — the only data any choice may use)
- UNSEEN A 2024-11-06 → 2026-03-19
- UNSEEN B 2026-09-21 → 2026-11-05 (small)

## The 20 levels (all fixed before the signal bar trades)
Prior NY day (09:30-15:59): high, low, close, POC, value-area high, value-area low (6). Overnight (18:00 → 09:29): high, low, POC,
value-area high, value-area low (5). Prior week's NY high and low (2). VWAP anchored at 18:00 and its ±1 and ±2 SD bands, through
the previous minute (5). The 09:30-09:34 range high and low, from 09:35 (2). Profiles: each bar's volume spread evenly over its
low-high range, bin ≈ 0.005 % of price (1 point at 20,000); value area = 70 % grown from the POC.

## Signal (at the close of a 1-minute bar 09:30 … 10:29; entry at the next bar's open, so entries 09:31 … 10:30)
- VALUE: V1 = prior-day POC, V2 = the 18:00 VWAP.
- Direction = towards value: long when the bar closes below VALUE, short when it closes above.
- A level signals when the bar's range contains it AND the bar closed back on the trade's side of it (long: close above the level;
  short: close below) — the level held.
- Order-flow rule on that bar (delta = buy − sell aggressor volume): F0 none · F1 absorption: delta against the trade ≥ 10 % / 20 %
  of volume (aggression into the level that failed) · F2 initiative: delta with the trade ≥ 10 % / 20 % · F3 volume ≥ 1.5 × the mean
  of the previous 20 one-minute bars. (6 rules.)
- Only the day's FIRST signal minute among the kept levels is traded: one trade a day.

## Trade
1 R = s × ATR14 (mean of the 14 prior NY ranges), s = 0.10 / 0.15 / 0.20, stop 1 R from the entry. Exits: E1 half off at +0.75 R,
the rest's stop to the entry, target +3 R · E2 all out at +1 R · E3 all out at +2 R. Flat at the 15:54 close. Stop is checked
before the target inside a bar; a bar that opens past the stop fills at the open; every stop fill is 0.50 point worse. After the
half is taken, the runner is stopped at the entry in the same bar if that bar closes back at or beyond the entry.
Cost 1.25 points a trade (= $2.50 per micro, the seller's instrument); 0.25 point (1 NQ at $5) printed as a second read.

## Tuning (TUNE only) — 108 cells = 2 VALUE × 6 flow rules × 3 stops × 3 exits
For each cell: a level is KEPT if, traded alone (its own first signal of the day), it has ≥ 5 trades and mean R > 0 in TUNE. The
cell's system = first signal minute among its kept levels. The LOCKED cell = the highest t-statistic of R in TUNE with ≥ 60 trades.
Nothing is chosen after this step.

## Verdict (the locked cell, on PRE + UNSEEN A + UNSEEN B, which it never saw)
PASS if all four hold, else FAIL:
1. ≥ 100 trades, mean R > 0 and t ≥ 2 pooled.
2. Mean R > 0 in PRE and in UNSEEN A separately.
3. Random-minute control: the same days, a random bar 09:30-10:29 instead of the signal bar, same direction rule, stop and exit,
   300 draws — the real mean R is at or above the 95th percentile.
4. Profit factor ≥ 1.3 in dollars at $250 risk (whole micros, at least 1).
A PASS is a candidate for a dry run, not a trade.

## Printed without a verdict
- All 108 cells: mean R in TUNE vs unseen, share positive in each, rank correlation — how much of the tuned result survives.
- The 10 best TUNE cells, each on unseen data. The untuned baseline (all 20 levels, F0, V1, s 0.15, E1).
- Per level, the locked cell's rules traded alone: TUNE vs unseen.
- The locked cell at $250 risk beside the seller's claims: trades, win rate, profit factor, net, max drawdown, months in profit,
  average stop, median minutes in the trade, worst day.
- The locked cell's price-only twin (same levels, stop, exit, VALUE; flow rule off) on 2010-07 → 2023-02, by 2010-19 / 2020-23.

Program research/programs/level_flow_first_signal.py → out/level_flow_first_signal.txt. One run (SMOKE=1 prints day counts, level
coverage and TUNE signal counts only — no trade results). No rule changes after the run.

## Result 2026-11-24 (after the run; rules unchanged) — out/level_flow_first_signal.txt
Run by hand at 15:26 ET on the founder's word ("run backtests"); research_run.sh would have refused until 16:30.
**FAIL, all four checks.** Flow days: PRE 169, TUNE 246, A 328, B 33.
Locked cell (highest TUNE t of 108): V1 prior-day POC · absorption 10 % · stop 0.20 ATR · exit 2 R · 8 kept levels (PD VAL, ON high,
ON low, ON VAH, VWAP, VWAP+1, OR5 high, OR5 low).
- TUNE: 157 trades, +0.277 R (t +2.39), win 45 %, PF 1.47, +$8,290 at $250 risk, drawdown −$1,901.
- Unseen: 332 trades, +0.004 R (t +0.05), win 35 %, PF 1.01, +$486, drawdown −$7,445. PRE −0.112 R, A +0.095 R, B −0.318 R.
- Random-minute control: real +0.004 R vs draws' mean +0.013 R, beats 44 %.
How much tuning alone produces: of the 86 cells with ≥ 60 TUNE trades, 99 % are positive in TUNE (median +0.092 R) and 5 % on unseen
data (median −0.081 R); rank correlation +0.17. Of the 8 kept levels 3 stay positive unseen. 9 of the 10 best TUNE cells are negative unseen.
Untuned baseline (all 20 levels, no flow rule): negative in every period (−0.226 / −0.066 / −0.025 / −0.277 R).
Price-only twin before the flow data: 2010-19 −0.205 R (t −6.9; 0.25-pt cost −0.083 R), 2020 → 2023-02 −0.050 R.
Seller's claim for comparison: 632 trades, +0.349 R, 66.6 % wins, PF 2.01, +$44,983, drawdown −$2,088.
Reading: a year of tuning with per-level selection turns nothing into +0.28 R with a clean equity curve; none of it carries over. This
does not test the seller's own (unpublished) rules. Differences from theirs: one trade a day instead of one per signalling level;
our stops are ATR-based. Levels + minute order flow stay closed.
