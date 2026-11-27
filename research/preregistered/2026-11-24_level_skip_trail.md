# Levels on the trades that already work: a skip rule and a level-armed trail (pre-registered 2026-11-24, before any run)

Founder: "what else can we test with the levels" → "test the skip rule and the trail". Levels have failed as ENTRY points in every
form (ledger, and 2026-11-24_level_flow_first_signal.md today). Two uses are left that change existing trades instead of making new
ones. Known before the run: on the flags the same skip idea failed (2026-11-10_flag_room_zones.md — the skipped trades were
profitable), which is why the flags are not in this test; and the gap retest's fixed 0.5 R trail passed for drawdown only together
with the path gate (2026-11-24_gor_trail_drawdown.md).

## Trades
Walk-forward lists on the hole-filled NQ cache (epochs are ET wall clock): GOR = gap_or_retest and CASC = so_cascade
(edge_lab_filled/out_filled/reports/<id>__full.wf_trades.csv), HOLD = the 10:00 momentum hold
(research/programs/out/hold_edge_lab/reports/hold_m1_1000.wf_trades.csv). Entry = open of the entry bar, 1 R = the list's stop_pts.
Periods: 2011-19 | 2020-01-01 → 2024-11-05 | 2024-11-06 → end.

## Levels (10, all fixed before 09:30)
Prior NY day high, low, close, POC, value-area high, value-area low (profile: each bar's volume spread over its range, 70 % value
area); overnight (18:00 → 09:29) high and low; prior week's NY high and low. ROOM = distance from the entry to the nearest level
AHEAD of the trade, in R (no level ahead = unlimited room).

## Part A — skip rule (6 cells = 3 books × room < 0.5 R, room < 1.0 R)
SKIPPED = trades with ROOM under the cut; KEPT = the rest. Result per trade = the list's net_pts ÷ stop_pts.
PASS (a skip candidate) if KEPT − SKIPPED mean R is positive in all three periods with at least 20 / 20 / 10 trades in each group,
Welch t ≥ 2 on 2020 → end, Holm p < 0.05 over the 6 cells, AND the kept book's drawdown (3 MNQ, $2.50 a micro) is smaller than the
whole book's in all three periods. Otherwise FAIL.

## Part B — level-armed trail (6 cells = 3 books × 2 rules)
The trade's LEVEL = the nearest level ahead that is at least 0.25 R away. Exits are re-walked on 1-minute bars; a bar is checked
against the stop set by earlier bars first; a moved-stop exit fills 0.50 point worse; if the moved stop is never hit, the list's own
exit stands. Trades with no such level keep the list's exit.
- L1: when price touches the LEVEL, the stop starts trailing 0.25 R behind the best price.
- L2: when price touches the LEVEL, the stop moves to the entry (no trailing).
- Fixed twins F1 / F2 (control): the same two rules armed at a fixed distance for every trade — the book's median LEVEL distance in
  R over 2011-19 — instead of at the level.
PASS (a dry-twin candidate) needs all four: D drawdown smaller than the list's in all three periods · B paired block bootstrap on
2020 → end (1,000 resamples of 20-trade blocks), drawdown smaller in ≥ 80 % · P net > 0 in each of the last two periods and at least
50 % of the list's net over 2020 → end · C the level matters: drawdown smaller than the fixed twin's in at least 2 of 3 periods and
net over 2020 → end at least the twin's. Dollars: 3 micros, $2 a point, $2.50 a micro a trade.

## Printed without a verdict
ROOM distribution per book; per cell the net a year, drawdown and win rate per period; how many trades reach their LEVEL.

Program research/programs/level_skip_trail.py → out/level_skip_trail.txt. One run (SMOKE=1 prints trade counts and the ROOM
distribution only). No rule changes after the run.

## Result 2026-11-24 (after the run; rules unchanged) — out/level_skip_trail.txt
**A skip rule 0 of 6 PASS · B level-armed stop 0 of 6 PASS.**
A. A level sits < 1 R ahead on 56 % (GOR), 54 % (CASC), 40 % (HOLD) of trades. The skipped trades are as good as the kept ones:
t +0.04 … +0.71, Holm p 1.00 in every cell; the only cell with the same sign in all three periods is GOR room < 1 R (kept +0.061 /
+0.261 / +0.103 R vs skipped +0.028 / +0.217 / −0.014, t 0.71). Drawdown does fall on GOR and CASC, but only because about half the
trades are gone — net falls with it (GOR 2020 → Nov-24 +$58,365 → +$27,503). On HOLD the skipped trades are the better ones in two periods.
B. About a third of trades reach their level. Trailing 0.25 R from the level (L1) raises the win rate by ~10-15 points and cuts net
by a quarter to a third; drawdown is smaller in all three periods only on CASC (−2,534 / −7,081 / −7,874 vs −3,435 / −7,552 / −10,534),
where the bootstrap is 66 % (need 80). Break-even at the level (L2) makes the last-2-years drawdown WORSE on all three books.
The level version beats the fixed-distance twin on 4 of 6 cells, so the level is not worse than an arbitrary distance — but neither
clears the drawdown rule.
Reading: levels do not sort these trades and do not mark a better place to tighten the stop. Levels are closed for skip and exit
use on GOR / CASC / HOLD as well. Nearest miss: CASC L1 (drawdown smaller everywhere, bootstrap 66 %).
