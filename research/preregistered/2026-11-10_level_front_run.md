# Front-running at liquidity levels — targets in front, stops past (pre-registered 2026-11-10)

Founder: "test" — after liquidity_gap.md (liquidity levels are touched 2-3 pp LESS than matched blank prices) the inference was:
(A) a target a few ticks IN FRONT of a liquidity level fills more often than one ON it; (B) a stop just PAST a swing is hit less
than an arbitrary stop at the same distance. Program: research/programs/level_front_run.py → out/level_front_run.txt.
Written BEFORE the run; not changed after (dated addenda only).

## Part 1 — touch profile (the mechanism)
Same data, levels and decision points as 2026-11-10_liquidity_gap.md (1m NQ + ES 2010-07 → 2026-11; untaken confirmed 5m 3/3
and 15m 5/5 swings + equal highs/lows = LIQ; PDH/PDL/ONH/ONL = SESS reported separately; decisions every 15 min 09:45-15:30 ET;
blank prices = the same-day grid 0.075-1.5 ATR, ≥ 0.05 ATR from any level, matched on 0.05-ATR distance bin × side × decision time).
For every level and every blank price record how far past it price trades (in ticks, the side of the level) within 60 min and by
15:55. Profile P(k) = P(price trades at level + k ticks), k = −8, −4, −2, −1, 0, +1, +2, +4, +8 (negative = in front of the
level, i.e. reached sooner; positive = beyond it). Blank profile standardised to the liquidity rows' cells.
Statistic: DiD = [P_liq(−2) − P_liq(+1)] − [P_blank(−2) − P_blank(+1)], percentage points, 95 % day-block Poisson bootstrap.
**Claim holds** if DiD ≥ 1.5 pp with the CI excluding 0 in NQ 2010-19, NQ 2020-26, NQ 2025-26 and ES (all), at the 60-min
horizon (by-15:55 reported too). Controls: shuffled liquidity/blank labels within cells (≈ 0), and levels shifted +0.2 ATR (≈ 0).
Note: 8 ticks = 2 NQ points; in 2010-12 0.05 ATR can be ~1-2 points, so neighbouring levels can sit inside the ±8-tick window —
reported, not fixed.

## Part 2 — on arm F's own trades
Trades: research/programs/out/flags_abkcfg_trades.csv (NQ, 3,068) and flags_abkcfg_trades_ES.csv (ES, 2,647) — the deployed
config replayed by data/flags_forward/wick_flag_replay (entry, stop = 1 tick past the wick, target = 2 × pole, flat 15:55).
Re-simulated on 1m RTH bars from the entry bar, one trade at a time exactly as listed (the list already holds ≤ 2 a day, one at a
time); stop and target in the same bar = stop (conservative). The re-sim convention is chosen to reproduce the CSV's exits on the
BASE variant and the match rate is reported; every variant uses the same re-sim.
(a) TARGET: liquidity levels at the entry minute (LIQ + SESS on the trade's side, untaken, confirmed before the entry bar). A trade
qualifies when such a level lies between entry and target within the last 15 % of the entry→target distance, or beyond the target
by ≤ 0.1 ATR (nearest one to entry if several). Variants: T0 target unchanged; T2 target = level − 2 ticks (long; + for short);
T4 = level − 4 ticks. Non-qualifying trades unchanged.
(b) STOP: S1 base (1 tick past the wick), S3, S5, S8 = 3 / 5 / 8 ticks past (same $ risk → measured in R; risk = |entry − stop|).
Control for (b): the wick is a 1-minute swing, so the clean "same distance, no swing" control is Part 1 (swing vs blank DiD);
Part 2 also reports the wick touch profile on the trades (P(price trades k ticks past the wick within the trade's life ignoring the
target, k = −2 … +8)).
Outcome per trade: R = (exit − entry)·side / risk − cost/risk, cost = $5 per contract (NQ 0.25 pt, ES 0.10 pt). $/yr at a fixed
$130 risk per flag (R × 130).
**PASS for a change** (all): net R/trade and net R/yr above the base in NQ 2010-19 with paired t ≥ 3; ≥ base in NQ 2020-26 and
2025-26; ES 2010-26 ≥ base. 2 target + 3 stop variants = 5 tests; ~0.25 would show t ≥ 2 by chance.
