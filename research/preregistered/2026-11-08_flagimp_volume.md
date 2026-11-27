# 2026-11-08 — Volume of the 1m wick flag itself (written before any result was computed)

Founder: "what can we do to improve the flag on the tick or 1m … can we do more research". Family: the TOTAL volume of the
flag's own 1-minute bars (data back to 2010-07, not order flow). The 24-feature entry-time test had no volume features.
Prior related reads (different detectors / exits, so not duplicates, but they set the prior low): flag_sequence (pole volume
≥ 0.8× session avg helped, thresholds read off all years), flag_filters (3m breakout volume > 1.5× +1-3 WR points),
flag_tiny_tp (flag volume < 0.7× pole: +2 pts but 2025-26 negative), flag_round3 (flag ÷ pole per minute: no stable sign),
flag_traits (quieter flag vs pole consistent but small). None was measured on arm D 1m with TIME-OF-DAY-MATCHED baselines.

## Baseline (unchanged rule)
Arm D, 1m chart only: config scratchpad cft1.json = config/lucid50flex_flags_gap_config.json with wf_tfs "1" (registrations
09:45-11:00, gap side only, stop order 1 tick past the wick candle, stop 1 tick past the wick, target = pole, flat 15:55,
one position, stop once green, ≤ 5/day). Replayed by research/programs/flagimp_volume.cpp, a copy of wick_flag_replay.cpp's
default (measured-move) path plus a volume gate; with GATE=base it must reproduce wick_flag_replay trade for trade.
Trades counted as 1 NQ: $ = (pts − 0.25) × 20; R = (pts − 0.25) ÷ |entry − initial stop|.

## Definitions (fixed now)
1m RTH bars of data/edge_lab/cache/NQ.csv. For a bar at session minute m (0 = 09:30) on day d:
baseline b(d,m) = mean volume of the bar at the same session minute over the previous 20 trading days that have it (needs
≥ 10 such days, else undefined); rv = volume ÷ b. Flag bars from the strategy's own measurements (wf_last_feat): wick candle
q = the bar at session minute mm, pole top h = q − flag_bars bars, pole start l = h − pole_bars + 1 (bar counts in the
session's bar list); flag = bars h+1 … q (includes the wick candle).
- POLE_RV = Σ volume(l..h) ÷ Σ b(l..h)
- CONTRACT = [Σ vol(h+1..q) ÷ Σ b(h+1..q)] ÷ POLE_RV (flag volume vs pole volume, both time-of-day matched)
- ENTRY_RV = rv of the minute in which the entry filled (known only at that minute's CLOSE → used as an exit, not an entry gate)
- DAY_RV = Σ volume(09:30 … q) ÷ Σ b(same minutes) (day's relative volume so far at registration)
Undefined feature (first 20 days of data) → the gate passes the trade.

## Variants (6, thresholds fixed now, not tuned)
- V1 POLE_RV ≥ 1.0 (pole on above-normal volume)
- V2 POLE_RV ≥ 1.5
- V3 CONTRACT ≤ 0.7 (volume dries up in the flag)
- V4 breakout-minute check: at the close of the entry minute, if ENTRY_RV < 1.0 and the trade is still open, exit at that
  close (scratch); otherwise unchanged
- V5 DAY_RV ≥ 1.0
- V6 V1 and V3 together
A gated-out signal is refused the way the replay refuses any signal (`not_executed`), so the strategy keeps looking and a
later flag the same day can trade (dynamic, what the bot would actually do).

## Periods, statistics, pass rule
Discovery 2010-07 → 2019-12, confirmation 2020-01 → 2026-11 (frozen definitions; nothing re-fit between them).
Per period: trades, win %, $ on 1 NQ, $/year, R per trade, and the DIFFERENCE vs baseline: per trading day
diff = variant $ − baseline $ (days where either traded), t = mean ÷ (sd ÷ √n).
PASS = difference > 0 in BOTH periods AND confirmation t ≥ 2 (or Holm-adjusted one-sided p < 0.05 across the 6) AND
confirmation $/year ≥ baseline's (follows from diff > 0) AND it beats its control (below) in confirmation.
Control (trend-day / regime check): for V1, V2, V3, V5, V6 a PLACEBO feature = the same measure on the SAME session minutes of
the PRIOR trading day (applied as a static filter to the baseline trades, same threshold). If the placebo improves as much,
the effect is the day's regime, not the flag's volume → FAIL. For V4 the control is a random scratch at the entry-minute
close with the same scratch rate (expected value read from the baseline trades, 200 draws, seed 20261108).
Also reported (descriptive only): static kept-vs-skipped R per period, and 2025-26.

## Results
(appended after the run)
Run 2026-11-08 (programs/flagimp_volume.cpp + flagimp_volume.py → out/flagimp_volume/report.txt; GATE=base reproduces
wick_flag_replay trade for trade, 989 trades 2010-07 → 2026-11-06). **ALL 6 FAIL — no volume gate improves the 1m flag.**
Baseline 1 NQ: disc 571 trades 17.2 % win $8,285 (+0.155 R) · conf 418 trades 17.2 % $49,265 (+0.440 R) · 2025-26 90 $8,225.
Difference vs baseline (dynamic, per day), disc / conf:
- V1 POLE_RV ≥ 1.0: −$4,075 (t −1.56) / −$5,970 (t −0.74). FAIL.
- V2 POLE_RV ≥ 1.5: −$4,300 (t −1.20) / −$26,745 (t −1.80). FAIL.
- V3 CONTRACT ≤ 0.7: −$5,080 / −$53,765 (t −2.70 — significantly WORSE). Static kept R flips: disc +0.29 vs skipped +0.09,
  conf −0.22 vs +0.54; the prior-day placebo shows the same conf split (+0.02 vs +0.48), so it is a which-minutes artefact,
  not the flag's volume. FAIL (both directions unstable).
- V4 scratch on a quiet breakout minute: −$5,820 (t −2.06) / −$27,280 (t −2.25); no better than scratching at random at the
  same rate (beats 58-62 % of 200 random draws). FAIL.
- V5 DAY_RV ≥ 1.0: −$3,055 / −$1,585 (t −0.18). Raises R per trade in conf (+0.59 vs +0.44) but the skipped trades still
  make money, so $ falls. FAIL.
- V6 V1 + V3: −$7,845 / −$54,115 (t −2.69). FAIL.
Holm-adjusted one-sided p = 1.000 for all six. Arm D unchanged; flag volume (pole, contraction, breakout minute, day RVOL)
is closed for the 1m wick flag.
