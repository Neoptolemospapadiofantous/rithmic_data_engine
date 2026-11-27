# 2026-11-08 — Exits not yet tried on the 1-minute gap-side wick flag (arm D, 1m chart only) (written before any result is computed)

Founder: "what can we do to improve the flag on the tick or 1m … can we do more research". Workflow lane EXITS, KEY = exit.
Read-only; no tracked file is edited.

## Base (the reference, frozen)
TrendStrategy mode wick_flag, arm D's config with `wf_tfs "1"` (1-minute chart only), registrations 09:45-11:00 (wf_from 15, wf_to 90),
gap side only, stop order 1 tick past the wick candle, stop 1 tick past the wick, target = the pole (measured move), flat 15:55, one
position at a time, stop once the day is green, ≤ 5 a day, the config's own $-sizing for the green-stop / daily-loss bookkeeping.
Config: scratchpad copy cft1.json (identical to config/lucid50flex_flags_gap_config.json except wf_tfs "1").
Replay: research/programs/flagimp_exit.cpp = a copy of research/programs/wick_flag_replay.cpp (the strategy's own code drives entries)
with the exit modes below added; with no new option set its output must be byte-identical to wick_flag_replay's (checked before scoring).
Every variant is a FULL replay (entries re-run through the strategy), so one position at a time, the green stop and the daily-loss stop
all react to the variant's own exits — no overlapping positions.
NQ 1-minute bars data/edge_lab/cache/NQ.csv, 2010-07 → 2026-11-06; the bar's tick path is open, low/high, high/low, close (as the replay).

## Variants (6 counted; Holm over these 6)
V1 THIRDS 1R / 1×pole / 2×pole — ⅓ off at entry + 1 R, ⅓ at entry + 1 × pole, ⅓ at entry + 2 × pole (targets sorted by distance if the
   pole is < 1 R); the rest keeps the wick stop; 15:55 flat.
V2 RUNNER — ½ off at 1 × pole; the other half's stop moves to the entry, NO second target, held to 15:55 (new SPLIT_REST=hold).
V3 5-MINUTE FAILED-BREAK EXIT — measured-move target and wick stop unchanged; once a 1-minute close has been ≥ entry + 1 R (long; mirror
   for shorts), exit at the close of the first completed 5-minute clock bar (09:30-anchored: minutes ending :34, :39, …) whose close is
   back INSIDE THE FLAG: below the flag's top for a long (above the flag's bottom for a short). Flag top for a bull = the pole top H,
   reconstructed exactly from the strategy's own entry features as H = flag_ext + dir × pull × pole (the box the flag bars stayed in).
V4 TIME EXIT 11:30 — flat at the close of the 11:29 minute if the target / stop have not ended the trade (replay EXIT_AT=1130).
V5 TIME EXIT 13:00 — the same at 13:00 (EXIT_AT=1300).
V6 TARGET 2 × POLE for the whole position (replay EXIT_TGT=2).
Descriptive only (not counted, not eligible): EXIT_AT=1200 (the 12:00 cut already failed on all charts, 2026-11-06 battery 7 V6) —
reported so the 11:30 / 12:00 / 13:00 curve is visible.

## Measurement
Each trade's P&L on 1 NQ = pts × $20 − $5 (0.25 pts cost a trade; a split trade's pts are already the average over its parts, one $5).
R per trade = (pts − 0.25) ÷ |entry − initial stop|. Win = $ > 0.
Periods: DISCOVERY 2010-07-01 → 2019-12-31, CONFIRMATION 2020-01-01 → 2026-11-06. Per period and variant: trades, win %, $ on 1 NQ,
$ per year, R per trade, and the DIFFERENCE vs the base on the same days: daily $ (variant − base) over every session where either has a
trade, mean, sum and paired t; p two-sided from the t (normal approx.).
Control: an exit leaves the entries unchanged except for green-stop / daily-loss knock-ons, so the same-day paired difference IS the
control (no trend-day selection is possible: every variant trades the same flags). For V4 / V5 the base's P&L after the cut is also
reported (is the edge in the late session?).

## Pass rule (each variant)
1. daily difference vs base > 0 in BOTH periods;
2. confirmation paired t ≥ 2, OR Holm-adjusted (6 variants) confirmation p < 0.05;
3. $ per year in confirmation not lower than the base's (automatic if 1 holds; checked anyway).
A pass → a paper / dry variant candidate only; nothing live changes from this file.

## Results
(appended after the run)
Run 2026-11-08 (programs/flagimp_exit.cpp → out/flagimp_exit/*.csv; programs/flagimp_exit_score.py → out/flagimp_exit/score.txt).
Base output byte-identical to wick_flag_replay.cpp (checked). Base: DISC 571 trades, win 17.2 %, +$8,285 (1 NQ), +0.155 R;
CONF 418 trades, 17.2 %, +$49,265, +0.440 R.
| variant | DISC $ / R per trade / diff per session (t) | CONF $ / R per trade / diff per session (t) | verdict |
|---|---|---|---|
| V1 thirds 1R / 1× / 2× pole | +6,556 / 0.092 / −3.78 (−0.90) | +43,549 / 0.400 / −17.43 (−0.84) | FAIL |
| V2 runner ½ at pole, rest BE to 15:55 | +11,302 / 0.235 / +6.60 (+1.39) | +60,475 / 0.571 / +34.18 (+1.35) | FAIL (t < 2) |
| V3 5m close back in flag after +1R | +1,480 / −0.005 / −14.89 (−2.03) | +29,850 / 0.271 / −59.19 (−1.77) | FAIL (hurts) |
| V4 time exit 11:30 | +8,410 / 0.176 / +0.27 (+0.07) | +37,570 / 0.316 / −35.66 (−1.77) | FAIL |
| V5 time exit 13:00 | +8,275 / 0.186 / −0.02 (−0.01) | +44,725 / 0.391 / −13.84 (−1.31) | FAIL |
| V6 target 2 × pole | +12,420 / 0.233 / +9.05 (+1.02) | +78,965 / 0.732 / +90.55 (+2.06) | PASS by the rule (t ≥ 2), Holm p 0.24 — weak |
Descriptive: 12:00 cut −1.41 / −27.13 per session; split ½@1× + ½@1.5× +2.56 (t 0.77) / +43.77 (t 2.64).
Time exits: the base trades still open at 11:30 / 12:00 / 13:00 are worth +$28.9k / +$21.1k / +$12.4k in CONF at the cut AND keep
earning after it — the edge is partly in the late session; cutting it never helps.
V6 caveats: discovery t only 1.02; CONF gain concentrated in 2022 (+$11.9k) and 2025 (+$11.6k), 2024 −$4.2k, 2019 −$2.6k (11/17
years ≥ 0); max drawdown deeper (CONF −$11.3k vs −$10.2k; DISC −$3.7k vs −$2.5k); win rate falls to 12-15 %. Post-hoc neighbours (NOT
counted, reported for shape): 1.75× +4.2 (t 0.5) / +82.6 (t 1.9); 2.5× +14.4 (1.5) / +113.3 (2.3); 3× +17.0 (1.6) / +93.9 (1.8);
2× from 09:30 +7.1 (0.8) / +114.8 (2.6) — a smooth plateau, all positive both periods, but none reaches t 2 in discovery.
Reading: a farther target lets the 1m gap-side flag's trend-day runners run (66 trades end at 15:55 instead of 7); the 2010-19 gain is
small and not significant. Candidate for a paper / dry twin of arm D's 1m leg with EXIT_TGT=2 next to the split — nothing live changes.
