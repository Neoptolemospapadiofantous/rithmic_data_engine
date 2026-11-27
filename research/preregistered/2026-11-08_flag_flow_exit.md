# 2026-11-08 — Order-flow early exit right after a gap-side flag's entry (written before any feature is computed)

Founder: "test" (the order-book list of 2026-11-07, idea 1: exit early when the flow turns against the trade in the first 30-60 seconds).
The 11-06 study (book AT the break) and the 11-07 study (book DURING the formation) found nothing that separates winners from losers
before the entry; this one asks whether what happens in the first seconds AFTER the fill does. Only features our LIVE feed can
compute: trade prints with aggressor side, and the top of book (best bid / ask and their sizes) — no depth beyond the best level.
Read-only; research/programs/mbo_flag_flowexit.cpp (per-trade measurements) + flag_flow_exit_score.py (analysis).

## Trades and data
Arm D (gap side) base replay research/programs/out/flag_pullback/nq_break.csv (the strategy's own code), entries inside the MBO archive
(/home/theone/Desktop/bot/data/raw/mbo, Databento GLBX NQ.c.0 MBO, 2023-03-01 → 2026-03-19). Entry minute ET → UTC with the day's
offset (zoneinfo), as mbo_flag_break_score.py. Instrument: the day's front contract = the instrument with the most prints since the start
of the UTC day (counts reset each UTC day, so a roll week follows the new front month; the 11-07 tool's month-cumulative count can lag a
roll). Book rules = mbo_flag_break.cpp's Book.
FILL = the first print at or through the trigger (the replay entry price; ≥ for longs, ≤ for shorts) from the entry minute on, within
120 s; trades without one are excluded and counted.

## Measurements over [fill, fill + W], W = 30 s and 60 s
- AGG(W) = aggressor volume in the trade's direction ÷ all volume (prints of the front contract).
- IMB(W) = time-weighted mean of (same-side best size − far-side best size) ÷ (sum) — for a long, bid size vs ask size at the best levels.
- PX(W) = the last print price at fill + W.
- DONE(W) = the stop or the target (the replay's prices) printed in [fill, fill + W] — the trade is over and no rule acts.

## Rules (each at W = 30 s and W = 60 s → 6 cells)
- E1 FLOW: if not DONE(W) and AGG(W) < 0.45 → exit at PX(W) − 1 tick (against the trade).
- E2 BOOK: if not DONE(W) and IMB(W) < −0.20 → exit at PX(W) − 1 tick.
- E3 PRICE (the control): if not DONE(W) and PX(W) is on the losing side of the entry (< entry for a long) → exit at PX(W) − 1 tick.
Otherwise the trade keeps its replay result (stop / target / 15:55).
Net R at today's cost exactly as mbo_flag_break_score.py (flag_pullback_score.py formula, ATR inputs_20261106/nq_atr_edge_lab.csv):
replay trades c = 1.36 pts (+0.5 on stops); an early exit c = 1.36 pts (its 1-tick slippage is in the price).

## Test
DISCOVERY 2023-03 → 2024-09, CONFIRMATION 2024-10 → 2026-03. Per cell, per trade: Δ = R with the rule − R without (0 when it does not
act). PASS = mean Δ > 0 in discovery with a Holm-adjusted (6 cells) one-sided p ≤ 0.05 (normal approximation of the paired t) AND
mean Δ > 0 in confirmation with one-sided p ≤ 0.05 AND, for E1 / E2, mean Δ above E3's at the same W in BOTH periods. Reported per
cell: share of trades exited, R of the exited trades had they been held (their replay R) vs at the early exit, and medians of AGG / IMB
for target-hit vs stopped trades. A period with < 100 scored trades → "too small to conclude", said plainly. A pass is a hypothesis for
a dry-run exit (the executor's book exits already exist), not a live change.

## Results
(appended after the run)
Run 2026-11-08 (mbo_flag_flowexit.cpp over the 37 MBO months → out/flag_flow_exit/features.csv; flag_flow_exit_score.py →
out/flag_flow_exit/score.txt). 303 arm-D trades in the archive, 301 scored (2 without a fill print in 120 s); discovery 159 trades
(+0.337 R), confirmation 142 (+0.357 R). Fill median 6.1 s into the entry minute. **0 of 6 cells pass — every early exit loses.**
Δ per trade (with − without), discovery / confirmation:
- E1 flow, 30 s: −0.030 / −0.062 (exits 13 % / 9 %; exited trades held −0.36 / +0.28 R, early −0.59 / −0.45). 60 s: −0.015 / −0.097
  (exits 6 % / 4 %; held −0.25 / +2.17, early −0.53 / −0.60).
- E2 book, 30 s and 60 s: never acts — the time-weighted best-level size imbalance never reached −0.20 (medians ≈ 0.00 for winners and
  losers alike), so the rule cannot exit anything.
- E3 price control, 30 s: −0.155 / −0.407 (exits 46 %; those trades held −0.03 / +0.53 R, early −0.37 / −0.34). 60 s: −0.151 / −0.280.
Medians target-hit vs stopped: AGG(30 s) 0.546 vs 0.518, AGG(60 s) 0.536 vs 0.514, IMB ≈ 0 for both. By 60 s only 13 % of trades
have printed their stop or target. Reading: the first minute after a flag's fill does not tell winners from losers well enough to act
on — the flags that look weak early still earn on average when held (confirmation: +0.28 to +2.17 R), so cutting them gives the edge
away. Together with the 11-06 (at the break) and 11-07 (during the formation) studies: no order-book or flow signal around these flags
is usable at this sample size.
