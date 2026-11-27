# Gap retest with a 0.5 R trailing stop — drawdown first (pre-registered 2026-11-24, before the run)

Founder: "how can we secure profits … improve, the order is: drawdown · the faster the better · maybe trail · maybe break even" →
"yes write it … and run after 16:30". An exploratory table (scratch, 8 exits × gap retest and cascade, 2011-26) showed one exit that
fits that order: a 0.5 R trail on the gap retest. Breakeven and time cuts were worse; the cascade had no clean cell; flags and the 10:00
trade are closed (rows 2026-11-19: flag_be_levels, flags_1nq_smooth, m10_runner_trail). This test judges that one exit.

SEEN BEFORE REGISTRATION (so not new evidence): on NQ without a slippage charge the 0.5 R trail had a smaller drawdown than the base in
all three periods (−$2.3k vs −$4.1k, −$4.1k vs −$4.3k, −$6.9k vs −$8.6k at 3 MNQ), 59-68 % winners, 38-64 minute median hold, and less
than half the base profit in 2020-24. NEW in this run: a slippage charge on every moved-stop exit, the paired bootstrap, the second
market (ES list on ES bars) and the path-gate cell.

## Trades and exits
gap_or_retest and es_gap_or_retest walk-forward lists (edge_lab_filled/out_filled/reports/<id>__full.wf_trades.csv), re-walked on the
hole-filled 1-minute caches (NQ.csv, ES.csv). Entry = open of the entry bar, 1 R = the list's stop_pts.
- BASE: the list's own exit and gross points.
- TRAIL: from the entry bar on, each bar is checked against the stop set by EARLIER bars first; then the best favourable excursion is
  updated and, once it is ≥ 0.5 R, the stop becomes best − 0.5 R. A moved-stop exit fills 2 ticks worse than the stop (NQ 0.50, ES 0.50
  points). If the moved stop is never hit the list's exit stands.
- GATE: skip the trade when the signed path efficiency of the 45 minutes before the entry is ≤ +0.14 (the fixed LOW cut of
  2026-11-24_path_winrate.md, P2; trades with no path value are kept).
Cells: T1 = TRAIL, all trades. T2 = TRAIL + GATE. Both against BASE, all trades.
Dollars: 3 micros, $2 a point MNQ / $5 MES, $2.50 a micro a trade. Periods: 2011-19 | 2020-01-01 → 2024-11-05 | 2024-11-06 → end.
Drawdown = deepest fall of the trade-by-trade closed equity inside the period.

## Pass rule (each cell; all four needed)
- D  drawdown smaller than BASE in all three periods (NQ).
- B  paired block bootstrap, NQ 2020 → end: 1,000 resamples of 20-trade blocks, the same trades for both arms; the cell's drawdown is
     smaller than BASE's in at least 80 % of resamples.
- P  net > 0 in 2020-24 and in the last two years, and net over 2020 → end at least 50 % of BASE's.
- M  second market: on the ES list the same cell has a smaller drawdown than ES BASE in at least 2 of the 3 periods and net > 0 over 2020 → end.
PASS = a CANDIDATE for a dry-run twin next to the plain gap retest; it needs forward trades. Anything else = FAIL, keep the exit.

## Description (no verdict)
Per arm and period: net $ a year, drawdown, winners %, median minutes held, longest run without a winner. Sensitivity: trails 0.4 / 0.6 /
0.75 R on NQ (drawdown and net only).

Program research/programs/gor_trail_drawdown.py → out/gor_trail_drawdown.txt. One run (SMOKE=1 prints trade counts and the re-walk
parity of the base only). No rule changes after the run.

## Result 2026-11-24 (after the run; rules unchanged) — out/gor_trail_drawdown.txt
Run by hand at 15:26 ET on the founder's word ("run backtests"); research_run.sh would have refused until 16:30.
**T1 (0.5 R trail) FAIL · T2 (0.5 R trail + path gate) PASS (candidate).** 3 MNQ, $2.50 a micro, moved-stop exits 2 ticks worse.
NQ, net $ / yr · deepest drawdown · win rate, by 2011-19 | 2020 → Nov-24 | last 2 yrs:
- BASE: +491 · −4,072 · 44 % | +12,044 · −4,300 · 52 % | +2,995 · −8,567 · 44 %
- T1:   +225 · −2,477 · 55 % | +5,022 · −4,130 · 68 % | +7,536 · −6,987 · 65 %
- T2:   +380 · −1,761 · 58 % | +5,668 · −2,448 · 71 % | +5,935 · −5,421 · 66 %
T1: drawdown smaller in all 3 NQ periods, bootstrap 80 %, profit 61 % of base — but on ES the drawdown is smaller in 1 of 3 periods
(−5,592 / −5,531 / −1,535 vs −5,337 / −3,691 / −2,495) → FAIL on the second market.
T2: drawdown smaller in all 3 NQ periods, bootstrap 93 %, net 2020-24 +$27,466 and last 2 yrs +$11,846 (61 % of base since 2020),
ES drawdown smaller in 3 of 3 and ES net +$11,915 since 2020 → PASS. Hold time falls from 130-209 to 40-72 minutes.
Cost of the pass: less than half the base's profit in 2020 → Nov-24 (+5,668 vs +12,044 a year); more in the last 2 years.
Trail-width sensitivity (no verdict): 0.4 R is worse, 0.6 R similar, 0.75 R keeps more profit and loses the drawdown gain.
Disclosed before: the NQ no-slippage trail result was seen before registration; the path gate passed its own test (path_winrate P2)
the day before, so T2 stacks two things chosen on the same history. Candidate for a dry twin of the gap retest, not a change to a
running book.
