# 2026-11-05 — Better R on the gap-side flags: stop, target, entry, gap size, second chance, time stop (written before the run)

Founder: "what else can we do to get a better R" → "do all". Base = arm D's rule (all 1-5 m wick flags, 09:45-11:00, measured move,
green stop, ≤ 5, one position, wf_gap). Read-only: research/programs/wick_flag_replay.cpp with exit options (env EXIT_STOP / EXIT_TGT
/ EXIT_TIME) and research/programs/flag_r_levers.py. Outcome per trade = net R on ITS OWN stop at today's cost
(gross R − (1.36 + 0.5 on stop exits) ÷ (own stop × 307 ÷ day ATR)) — with risk sizing ($130 a flag) net $ = net R × $130, so variants
with different stops compare fairly.

## Levers and grid (fixed now)
1 STOP: wick (base, 1 tick past the wick candle) · flag (1 tick past the flag's extreme) · cap (wick, but at most 1.5 × the chart's
  average bar from the entry).
2 TARGET: 0.75 × pole · 1.0 (base) · 1.25 · split (half at 1.0, half at 1.5; the stop stays for the remainder).
3 ENTRY: the stop-order break of the wick candle (base, W2) vs entering at the wick candle's close (W1) — already in the 2026-10
  flag_wickentry research (out/flag_wickentry.txt); reported from there, not re-run.
4 GAP SIZE: |09:30 gap| ÷ ATR terciles (cut on 2010-22) of the gap-side flags.
5 SECOND CHANCE: all flags of a leg (base) vs the first flag of the leg only (wf_first_pb).
6 TIME STOP: none (base) · exit at the close of the minute when 15 / 30 / 60 minutes have passed without a 1-minute close ≥ +1 R.
Grid run: STOP × TARGET (12 cells) at no time stop, then TIME STOP (3) on the base; lever 5 on the base.

## Decision
Per variant: net R per trade by era (2010-18 / 2019-22 / 2023-26) and per flag-day. WALK-FORWARD 2016-26: each year uses the variant
(of the 12 + 3 + first-pb) with the best net R per trade over the earlier years (≥ 100 trades). A lever is adopted only if the
walk-forward pick beats the base by ≥ +0.05 R per trade pooled, with a paired per-day t ≥ 2, AND on 2023-26 alone. Otherwise the base
stays. Gap size: a threshold is adopted only if its tercile ranks hold on 2023-26 with ≥ 60 trades per cell and a ≥ 0.15 R spread.
A passing lever becomes a paper variant (forward), never a direct change of the dry arms.

## Results
(appended after the run)
Run 2026-11-05 ~00:40 Cyprus as written (out/flag_r_levers.txt; arm D config, 2010-26). Net R per trade (own stop, today's cost):
BASE (wick stop, 1.0 × pole) +0.228 / +0.405 / +0.310 (2010-18 / 2019-22 / 2023-26), all +0.292 (t 3.7).
1 STOP: flag-extreme stop +0.221 / +0.427 / +0.237 (worse lately); the 1.5-bar cap is identical to the base — the wick candle is
  rarely wider than 1.5 average bars (2026-11-04's 86-pt stop was ≈ 1 average bar on a fast morning; a cap cannot fix that).
2 TARGET: 0.75 × pole clearly worse (+0.162 all); 1.25 × +0.161 / +0.553 / +0.464 (all +0.328); split (½ at 1.0, ½ at 1.5) +0.221 /
  +0.526 / +0.404 (all +0.340) — the best cells, +0.04-0.05 R over the base, only in 2019-26.
3 ENTRY: W1 (wick candle close) loses R on every chart vs W2 (out/flag_wickentry.txt) — the bot's entry stays.
4 GAP SIZE: ranks flip — 2010-22 mid tercile best (+0.456), 2023-26 small best (+0.903) and big negative → no threshold.
5 FIRST FLAG OF THE LEG ONLY: +0.291 vs +0.292 — no difference (keep taking later flags).
6 TIME STOP: 15 min worse (+0.254), 30 min +0.283, 60 min = base.
WALK-FORWARD (best variant from earlier years, picks drift between 60-min, flag-stop split, cap split): +0.337 vs base +0.306 R per
trade; per-day difference +0.032 R, paired t 0.78; 2023-26 +0.035 (t 0.37).
**Verdict: no lever passes** (needed +0.05 R with t ≥ 2). The rule as built is already at the top of this grid; the only consistent
direction is "let winners run a bit further" (1.25 × or split), worth ~+0.04 R — inside the noise. Shorter targets, tighter or wider
stops, time stops, first-flag-only and gap-size filters do not help.

## Amendment (before its run) — break-even and R targets
Founder (on 2026-11-04's flag: +2.2 R at best, then −1 R): "ye but this should have been a win". Two exits not yet tested on the
gap-side flags, same trades, outcome and walk-forward rule as above:
- BE: once a 1-minute close is ≥ +1 R, the stop moves to the entry (target unchanged = the pole). EXIT_BE=1.
- RT: target = k × R from the entry (k = 1.5, 2, 3) instead of the pole; stop at the wick. EXIT_TGT=r1.5 / r2 / r3.
- BE + RT 2 and BE + RT 3. Adopted only by the same bar (walk-forward ≥ +0.05 R/trade over the base with paired t ≥ 2, and on
  2023-26 alone). One day — 2026-11-04 — is not evidence either way.
Amendment run (out/flag_r_levers_be_rt.txt). Net R per trade, all 2010-26 (2010-18 / 2019-22 / 2023-26): BASE +0.292 (+0.228 / +0.405
/ +0.310); BE at +1 R +0.166 (+0.103 / +0.265 / +0.201); target 3 R +0.104; BE + 3 R +0.046; 2 R +0.030; BE + 2 R −0.001; 1.5 R −0.012.
Walk-forward picks the BASE in every year 2016-26. 2026-11-04 itself: base −1 R (−$174); 1.5 R and 2 R targets would have won
(+$257 / +$343); BE scratched it (−$2) but then took two more flags that both lost (−$322 for the day).
**Verdict: FAIL — every one of these exits is worse over the 16 years**, most by far: the measured move's few big winners (5-10 R)
are what pay for the many −1 R flags; a 2 R cap removes them and break-even turns would-be big winners into scratches.
Trail on the gap-side flags (founder: "trail?"; research trail = after a 1-minute close ≥ +1 R the stop trails 1 tick past the previous
chart bar; wick_flag_replay.cpp `trail`, arm D config): net R/trade −0.057 / −0.076 / +0.094 (2010-18 / 2019-22 / 2023-26), all −0.030
(t −0.8), winners 42 % vs the measured move's +0.292 R with 20 % winners. 2026-11-04: trail +0.78 R (+$133) vs −1 R. **Worse — no change.**
