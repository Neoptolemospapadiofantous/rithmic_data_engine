# 2026-11-08 — Sub-minute entry timing on the 1-minute gap-side wick flag (written before any result is computed)

Founder: "what can we do to improve the flag on the tick or 1m … can we do more research". Family: ENTRY TIMING ON TICKS — does
going below one minute (how the break is entered, where the stop sits) change $ per trade on the SAME flags?
Read-only; research/programs/flagimp_entry.cpp (tick replay, a copy-and-extend of flag1m_tick.cpp) + flagimp_entry.py (scoring)
→ research/programs/out/flagimp_entry/.

## Trades (unchanged detection)
Arm D, 1-minute chart only: TrendStrategy wick_flag, config/lucid50flex_flags_gap_config.json with wf_tfs "1", registrations
09:45-11:00 (scratch copy cft1.json), replayed by data/flags_forward/wick_flag_replay over data/edge_lab/cache, entries
2023-03-01 → 2026-03-19 (the only period with MBO ticks). Each trade: side, entry minute (ET), trigger (= replay entry), stop,
target (= measured move), flat 15:55. Variants act on THESE trades one by one (the bot's day rules — one position, stop once green,
≤ 5, −$300 — are not re-run per variant; a variant that skips or changes a trade does not create new trades).

## Data / tick rules (as flag1m_tick.cpp)
Databento GLBX NQ.c.0 MBO, /home/theone/Desktop/bot/data/raw/mbo; front contract = most prints since the start of the UTC day; ET
minute → UTC with the day's offset. BREAK = first print at/through the trigger inside the entry minute (60 s); a trade without one is
excluded and counted. Fills: market/stop entry real = worst of (reference price, that print, best offer for a long / bid for a short
just before it); stop exit real = worst of stop, the print, best bid/offer; target = a print 1 tick THROUGH the target, filled at the
target; flat = first print ≥ 15:55 at the bid (long) / offer (short). The fill print does not also exit. Cost 0.25 pts a trade
(NQ $5) on top of the real fills. 1 NQ per trade ($20/pt).

## Baseline (B)
Stop entry at the trigger at the break (real fill as above), stop/target/flat as the replay.

## Variants (6)
- H5 / H15 / H30 — BREAK HOLDS N s (N = 5, 15, 30): at the first print at/after break + N s, enter at market IF that print is still at/
  through the trigger, has not reached the target, and the stop has not printed since the break; otherwise no trade. Stop and target
  prices unchanged.
- RT60 — LIMIT RETEST: no stop entry; after the break a limit at the trigger price lives 60 s. Filled (at the trigger) by the first
  print 1 tick THROUGH it (long: ≤ trigger − 0.25; conservative, no queue model); cancelled when the target prints first; unfilled =
  no trade. Stop and target prices unchanged. (A touch-fill version — print at the trigger — is reported as a sensitivity, not judged.)
- TS15 / TS30 — TIGHTER STOP: entry as B; stop = 1 tick past the extreme against the trade of the prints in the last W s before the
  break (W = 15 / 30; long: lowest print − 0.25), used only when tighter than the wick stop; target price unchanged.
Not included, and why: (c) "skip breaks whose first 10 s of prints show aggressive selling against" — already covered: AGG10 before
the break (2026-11-06_mbo_flag_break.md) and aggressor share 30/60 s after the fill as an exit (2026-11-08_flag_flow_exit.md E1), both
failed; a 10-s version is the same idea at a shorter window.

## Periods and test
DISCOVERY 2023-03-01 → 2024-09-30, CONFIRMATION 2024-10-01 → 2026-03-19 (the 2010-19 / 2020-26 split is impossible: ticks exist only
for 2023-03 → 2026-03). Per period and variant: trades, win %, $ on 1 NQ, R per trade (pts ÷ the variant's own initial risk), and the
paired per-flag difference Δ = variant $ − B $ (a skipped trade counts 0 − B $). Control for filters (H*, RT60): a random skip of the
same share of flags has expected Δ = − share × mean B $ — reported next to Δ.
PASS = Δ > 0 in BOTH periods, confirmation paired t ≥ 2 (or Holm-adjusted p < 0.05 over the 6 variants), and $/year not lower than
B's (Δ > 0 on the same flag set implies this). Expected ~110 flags per period: a ~$20/trade improvement needs a low-variance Δ to
reach t 2, so "not significant at this sample" is a likely and acceptable verdict, said plainly. A pass is a paper/dry candidate, not a
live change; nothing goes live without the founder.

## Results
(appended after the run)
Run 2026-11-08 (programs/flagimp_entry.cpp via flagimp_entry_run.py over 37 MBO files; flagimp_entry.py → out/flagimp_entry/score.txt).
222 arm-D 1m flags 2023-03-01 → 2026-03-19, 1 without a break print (excluded) → 221 scored: DISCOVERY 118, CONFIRMATION 103.
Sanity: B on ticks at exact prices equals the 1m-bar replay on 220/221 flags (+1,023.75 vs +1,023.50 pts) — bars and ticks agree.
B real fills cost only +0.04 pts/trade of entry slippage on average (max 2.25).

Real fills, 1 NQ, $5 a trade. B: disc 118 tr, 16.1 % win, +$3,950 (+$2,492/yr, +$33.5/tr, +0.39 R) · conf 103 tr, 19.4 %, +$15,090
(+$10,279/yr, +$146.5/tr, +0.68 R). Δ $/flag vs B (paired t), disc | conf:
- H5  (break holds 5 s; 51 % / 50 % of flags skipped): +33.0 (t 1.1) | −190.5 (t −2.27) → FAIL (flips sign; conf −$4,530 total)
- H15 (52 % / 47 % skipped): +8.0 (0.2) | −190.6 (−2.37) → FAIL
- H30 (48 % / 49 % skipped): +3.9 (0.1) | −153.8 (−1.94) → FAIL
  Half of all breaks trade back below the trigger within 5 s. The skipped half was −$6,205 in disc but +$16,240 (14 targets) in conf;
  on the kept flags the later market entry itself costs $40-65 a flag against B. Same flip as every flag filter before.
- RT60 (limit retest at the trigger, 60 s, fill on a print 1 tick through): +4.5 (1.84) | +5.7 (t 2.15, Holm p 0.126) — meets the
  letter of the rule (t ≥ 2), BUT: 97 % of flags fill, the median fill is 0.057 s after the break (the break burst itself, not a
  retest — no order sent after the break can be there), and the whole gain is 6 unfilled flags that all ended stopped (+ a few
  0.5-pt fill improvements). Post-hoc latency sensitivity (RT_LAT_MS=500, out/flagimp_entry/score_lat500.txt): disc −14.8 (t −0.66)
  | conf +14.1 (t 2.19) → flips sign → FAIL. Verdict: NOT an improvement; treat as an artefact of a 0-ms fill.
- TS15 (stop 1 tick past the last 15 s of prints; tighter on 113/118, 101/103): +19.6 (0.6) | −63.2 (−0.84) → FAIL
  (conf: 8 baseline target-hits become stops, −$18,800 of winners lost)
- TS30 (tighter on 86/118, 82/103): −9.4 (−0.3) | −58.5 (−0.99) → FAIL
Exact-price sensitivity gives the same picture. **0 of 6 pass.** Sub-minute timing does not raise $ per trade on the 1m flag: the stop
order at the trigger (B) is already within 0.04 pts of the ideal fill, waiting for confirmation costs price and throws away the
flags that pay, and a tighter stop turns the measured-move winners into stops. Bot unchanged.
