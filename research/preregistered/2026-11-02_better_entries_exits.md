# Better entries, stops and exits on the PROVEN signals (pre-registered 2026-11-02, before any run)

Founder: strategies with a HIGHER WIN RATE AND HIGHER P&L than what we trade now. Lane: keep the proven signals, change only
the entry price, the stop placement and the exit. No new signals.

## Signals (fixed, edge_lab trades, `--trades`, NQ 1m cache)

| id | signal | base bracket |
|---|---|---|
| P | 10:00 path × direction pair, `pd_source both` (gap side first, 45-min momentum side second, disagree = no trade), path ≥ 0.55 | stop 0.25 ATR, target 1R, flat 15:55 |
| C | so_cascade 09:50 / 10:30 / 11:00 / 11:30 (e3/soc_r3.json) | stop 0.25 ATR, target 3R, flat 15:55 |
| W | weak_day_long (prior IBS ≤ 0.3 and VIX ≥ 20, buy 09:30) (e3/wdl_fixed.json) | no stop, flat 15:55 |

Base trades are re-simulated by the scratch harness and must match edge_lab's gross points (parity printed).

## Already closed — NOT re-run

- Targets 0.33–1R, stop 1–2× (high_wr rows), wide stop 0.4/0.5 ATR + 0.3/0.5R target (wide rows) — win rate up, edge down.
- Limit 1 tick better at the decision minute on the pair (pair_cost_sizing, row 569) — fills 81 %, misses the best trades.
- Break-even at +0.5 / +1R and flat 12:00 / 13:30 on the cascade (2026-10-18_book_management).
- Thesis exits (vwap / open / stall / trails / runners): pair (row 192 "no thesis exit beats 2R"), cascade (rows 240, 476, 536),
  weak day (row 520), eu_close_cont (row 680).
- Decision time 09:50–10:15 on the pair (row 192 plateau) and 09:45/09:55/10:00 on the cascade (row 471).
- Take/skip models on these legs (row 679), conviction / VIX sizing (639–643), re-entry (2026-10-17_reentry), EMA stops/trails.
- Stops on the weak-day long (2026-11-01_prior_day_edges_with_stops: a stop removes the edge) — no structure stop for W.
- Limit at VWAP: on a path ≥ 0.55 day the price is beyond VWAP by more than the 0.25-ATR stop on most days, so a VWAP fill is
  after the stop; covered by E1 at 0.10 ATR.

## Tests (35 variants in 12 families; every number below fixed now)

Fills on 1m bars: a limit fills only if a bar trades 1 tick THROUGH it (long: low ≤ limit − 0.25). On the fill bar only the
stop is checked (never the target). Unfilled = no trade (counted as 0 on that signal day). Cost: edge_lab default 1.0 pt per
round trip for every variant (no credit for skipping entry slippage); live 3.5 pts reported as well.

- **E1 limit pullback** — limit at P0 − dir·k·ATR (P0 = the market entry price), valid N minutes from the signal bar.
  P, C: k ∈ {0.03, 0.06, 0.10}, N 15, two bracket rules: (a) FIXED levels (stop / target prices of the market trade),
  (b) RE-ANCHORED (stop k_stop·ATR and the R target measured from the fill). 6 variants each.
  W: k ∈ {0.05, 0.10, 0.20}, N 60, no stop. 3 variants.
- **E3 1-minute retrace** — wait for the first 1m bar that closes against the direction within 15 min (P, C) / 60 min (W),
  enter at the next bar's open. P, C: fixed vs re-anchored bracket (2 variants each); W: 1 variant.
- **S structure stop** (P, C) — S1 beyond the 09:30-to-signal range extreme (lod for a long) + 1 tick; S2 beyond the 5-minute
  signal bar's extreme (the 5 bars before entry) + 1 tick; clamped to [0.10, 1.00] ATR; target = the base R multiple of the
  new stop. 2 variants each.
- **X1 partial + runner** — half off at 0.5R, stop to break-even on the rest. P: runner target 1R or 2R (2 variants); C: half at
  1R, runner 3R (1 variant).
- **X2 conditional time stop** — exit at market N minutes after entry if the trade has not yet gone +0.25R (P, C: N ∈ {15, 30});
  W: exit at N if below entry (N ∈ {60, 120}). 2 variants each.
- **X3 break-even only after X** (P only): stop to entry once +0.5R / +0.75R is touched (2 variants).

## Method

- In-sample 2010-07 → 2024-12. Walk-forward per family: each month trades the family variant with the best net over the 12
  months before it (from 2011-07); the base is the same signal at its own bracket over the same months.
- Holdout 2025-01 → 2026-10 looked at ONCE, only for families that pass in-sample, with the variant frozen = best over the whole
  in-sample (single fixed setting).

## PASS bar (all)

1. Walk-forward net pts/trade AND win rate both above the base's; and net per SIGNAL DAY (missed fills = 0) not below the
   base's (higher P&L, not just higher per-fill).
2. Positive in ≥ 70 % of years 2011–2024 (≥ 10 of 14).
3. Controls: (i) random direction with the same modification — the candidate beats it in ≥ 95 % of 200 seeds; (ii) random-timing
   twin — same days, a random minute 09:45–13:55, the signal's direction, the base bracket vs the modification: the modification's
   lift per trade on the real signal must exceed its lift on the twins in ≥ 90 % of 200 seeds (otherwise the gain is mechanical,
   not signal-specific, and on bar data most likely fill optimism).
4. Holdout net > 0 with ≥ 30 trades.

Multiple testing: 35 variants; every count is reported.

## Result (2026-11-02, appended after the run; harness scratch be.cpp, parity 0 mismatches vs edge_lab on all 3 signals)

35 variants run as written (the "12 families" above is a miscount: P 6, C 5, W 3 = 14 families). **NOTHING PASSES** —
no family raises net per trade AND win rate over its base in the walk-forward 2011-07 → 2024-12, so the holdout was not
opened for any of them. Limit / retrace entries miss the best trades (net per signal falls with depth, and the lift is
worse on the real signal than on random-timing twins); structure stops only rescale the trade; break-even, partials and
time stops trade P&L for win rate. Near miss: pair half off at 0.5R + runner 2R — win 76 % vs 62 %, PF 1.68 vs 1.50,
14/14 years positive in-sample, but net/trade +5.04 vs +5.84 and no edge over twins (real > twin 97/200).
