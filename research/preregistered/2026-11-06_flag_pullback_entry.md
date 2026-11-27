# 2026-11-06 — Gap-side wick flags: enter on a PULLBACK instead of the break (written before the run)

Founder (on /flags/research): "if instead we go with the break, we go in in the pullback, or did we test this" → "ok retest".
Tested before only on the OLDER structural flag (2026-10-20 flag_stop_timing.cpp E2·S2: a buy limit at the flag's middle while it formed
beat the pole-top break, NQ bull 3-5 m +0.19 vs +0.07 R, ES +0.11 vs −0.04). Never on the current rule (TrendStrategy wick_flag).

## Variants (TrendStrategy knob wf_entry; everything else = arm D: gap side, $130 risk sizing, stop once green, ≤ 5, 09:45-11:00)
B  break (today): stop order 1 tick past the wick candle; stop 1 tick past its other extreme; target = trigger ± k × pole.
W  wickmid: at the wick candle's close, a LIMIT at the middle of the wick candle; stop and target unchanged (the target stays at the
   break's price, so W only changes the entry and therefore R).
F  flagmid: a LIMIT at the middle between the pole extreme and the flag's extreme against the trade ((H + flag low) ÷ 2 for a bull);
   stop 1 tick past the flag's extreme; same target price.
Both limits live for the break order's window (2 chart bars) and are cancelled if the break trigger trades first (the move left without
a pullback → no trade). One position at a time across charts, as today.
## Data / judging
NQ 2010-07 → 2026-11-05 replayed by research/programs/wick_flag_replay.cpp (the strategy's own code), ES via the same tool on the ES
cache. Net R per trade at today's cost (flag_pbo.py formula) AND per SESSION (missed trades = 0), eras 2010-18 / 2019-22 / 2023-26.
PASS (per variant vs B): R per SESSION higher than B in BOTH 2019-22 and 2023-26, paired by session bootstrap p ≤ 0.025 (2 variants),
and ES not worse than its B in 2019-26. Per-trade R alone is not enough — a limit that skips the best breaks can look better per trade.
A pass → a paper variant (wf_gap + wf_entry) before any dry arm.

## Results
(appended after the run)
Run 2026-11-06 (TrendStrategy wf_entry + 4 tests; replays out/flag_pullback/{nq,es}_{break,wickmid,flagmid}.csv; scored by
research/programs/flag_pullback_score.py → out/flag_pullback_score.txt; "today" = the current ATR, 479 NQ / 73 ES). The break replay
equals the old base byte for byte through 2026-10-12. **Both pullback entries FAIL.**
- WICKMID (limit at the wick candle's middle): more trades (1,577 vs 1,452), target hit 9 % vs 16 %, per trade +0.47 / +1.00 / +0.27 R
  vs break +0.26 / +0.44 / +0.34 (today cost). Per SESSION vs break: +0.11 / +0.18 / −0.02 R (today cost), 2019-26 +0.09, p 0.039 (bar
  0.025); at REAL cost −0.21 / +0.13 / −0.05, p 0.20; ES worse (−0.09 per session, p 0.96). Better in 2019-22 only — not both periods.
- FLAGMID (limit at the flag's middle, stop past the flag extreme): fewer trades (1,079), per session −0.02 / −0.03 / −0.09 vs break,
  p 0.95; ES ≈ the same as its break. The October flag-mid gain on the older flag definition does not carry over to the wick flag.
The break past the wick candle stays the entry (bot, page and plan unchanged; wf_entry default "break").
