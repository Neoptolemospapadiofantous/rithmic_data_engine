# 2026-11-02 — Mass web search, lane PRACTITIONER (prefix m2): futures-trader / educator rules for intraday NQ

Written BEFORE any run. Lane: futures.io/NexusFi, Reddit, TradingView NQ scripts, YouTube prop traders' rule sets, Raschke /
Connors / Brooks / Hougaard / Quantified Strategies. Goal (founder): a first Tradeify Growth 25K payout faster than the current
plan (~2.0 months median). Wanted: intraday setups OUTSIDE the family already traded (opening move, 10:00 momentum,
path × direction, gap retest, weak-day long, cascade). Every candidate was checked against research/README.md,
research/catalogue/*, research/preregistered/* and research/ideas/*.

Pass = readiness standard v2, no FAIL in R1-R9 (docs/readiness_standard.md) = RESEARCH-READY. edge_lab specs are cut at
2024-12-31 (2025-01 → 2026-10 holdout sealed); the readiness run removes the cut, exactly as scripts/readiness.sh does
(output kept in the scratch dir, not data/readiness). NQ, confirm ES. Costs: readiness v2 (today's size, today's cost).

## Candidates (source → rule → in ledger?)

| # | source | rule | in ledger? → test |
|---|---|---|---|
| 1 | Al Brooks, "20 gap bar" (Trading Price Action, Ch. 14; brookstradingcourse.com forum "20 gap bar buy setup" https://brookstradingcourse.com/support-forum/14-trends/20-gap-bar-buy-setup) | ≥ 20 consecutive 5m bars entirely above (below) the 5m EMA20, the first bar that touches the EMA → buy (sell) the first test, expecting a test of the extreme | NO (EMA pullbacks were tested — ema_pullback_60/htf, wk_ema_pb — but never conditioned on a 20-bar run that never touched the average) → `m2_20gapbar` |
| 2 | Al Brooks, "first moving-average gap bar" (same chapter; brookstradingcourse forum "20 gap bar buy and ema gap bar buy") | after ≥ 20 5m closes above (below) the EMA20, the first bar entirely below (above) it usually fails → buy (sell) it | NO → `m2_magapbar` |
| 3 | Raschke & Connors, Street Smarts — "Turtle Soup" (oxfordstrat spec https://oxfordstrat.com/?p=5513 ; luxalgo summary) applied to intraday bars | a new 20-bar low whose previous 20-bar low is ≥ 4 bars old, and the bar closes back above that old low → long; mirror short | PARTLY (failed breaks of yesterday's / overnight / OR15 levels: pr_fbo_lvl, pr_fbo_orb, *box_sweep_*; the rolling 20-bar Donchian with the age rule is new) → `m2_turtle_soup` (5m) |
| 4 | Raschke & Connors, Street Smarts — "Holy Grail" (therighttrader / tradingsetupsreview / mql5 article 24280) on 5m | ADX(14) > a and rising, +DI > −DI, a bar touches the EMA20 → buy stop at that bar's high (next bar only), stop at its low | NO (ADX never in the DSL or ledger) → scratch `s_holy_grail` |
| 5 | Raschke, "The Anti" (Street Smarts; therighttrader anti-setup; Scribd transcript: %K 7 smoothed 4, %D 10) | %D rising, %K pulled back below %D and hooks up → long next bar; mirror; 2-4 bar holds | NO (stochastic never tested; RSI/MACD as filters FAIL 10-18 — this is a trigger, not a filter) → scratch `s_anti` |
| 6 | Raschke, "Momentum Pinball" (Street Smarts; mql5 article 2825) | LBR/RSI = RSI(3) of the daily 1-day change; yesterday < 30 → buy stop at the first-hour high (> 70 → sell stop at the first-hour low), stop at the other side of the first hour, flat 15:55 | NO (first-hour breaks ib_break tested unconditioned; this daily oscillator gate is new) → scratch `s_pinball` |
| 7 | TradingView "NQ Hourly Retracements – 12y Stats with Levels" (https://de.tradingview.com/script/oJunuDml) | an RTH hour that opens inside the previous hour's range and sweeps its high (low) by ≥ s × that range returns to its own open 60-70 % → fade the sweep toward the hour open | NO (hourly-candle sweeps never tested) → scratch `s_hour_sweep` |
| 8 | Hougaard "School Run" (prorealcode forum, Trader Tom breakout) — break of the second 5m bar after the open | | SKIPPED — opening-move family (ORB) the brief excludes |
| 9 | Quantified Strategies Nasdaq: Mon/Tue IBS ≤ 0.1 long (https://www.quantifiedstrategies.com/?p=2164) | | SKIPPED — weak-day long family (IBS, D3-daily-sweep) |
| 10 | NexusFi "NQ trading around yesterday's high/low only" (break PDH/PDL on 90 % of days) | | YES — pr_fbo_lvl, pdbox_sweep_*, pc_pd_retest |
| 11 | Raschke 80-20 / Oops, ID/NR4, Crabel; Brooks H2 / second entry; Connors RSI-2; Keltner / MACD | | YES — wi_oops, wi_crabel_nr, flag B3 H2, rsi2 sweeps, indicator-filter study 10-18 |
| 12 | ICT / liquidity-sweep TradingView scripts, Hougaard "adding to winners", Reddit funded-account threads | | not mechanical (no written rule) or ICT lane — not run |

## Tests (26 variants)

edge_lab specs (`research/ideas/m2_*.json`, 12 variants), all 5m, flat 15:55:
- `m2_20gapbar` — scan 5m 10:00-15:00: bars 2..21 each have low > EMA20(5m) at their close (high < EMA20 for shorts) and bar 1's
  low ≤ EMA20 (high ≥) → with the run; stop stopk ATR (0.1 / 0.2), target rr (1 / 2). (4)
- `m2_magapbar` — scan 5m 10:00-15:00: bars 2..21 each close above (below) EMA20 and bar 1's high < EMA20 (low > EMA20) → with
  the run (the gap bar fails); stop stopk ATR (0.15 / 0.25), target rr (1 / 2). (4)
- `m2_turtle_soup` — scan 5m 10:00-15:00: bar 1's low < the 20-bar low of bars 2..21, that low sits in bars 5..21 (≥ 4 bars old),
  bar 1 closes back above it → long (mirror short); stop under bar 1's low + 0.02 ATR; target rr (1 / 2), and the same with the
  old-age rule dropped (age 0 / 1). (4)

Scratch simulator (`scratchpad/mass/practitioner/m2sim.py`, round 1's loader on the 1-min NQ / ES cache, RTH only, edge_lab
trade-file format, stop-before-target inside a minute, walk-forward = each month trades the variant best over the previous 12
months, max one open position, flat 15:55), 14 variants:
- `s_holy_grail` — 5m RTH bars (Wilder ADX/DI 14 and EMA20 run continuously over RTH bars), decision bars 10:00-15:00: ADX > a and
  above the previous bar, +DI > −DI, low ≤ EMA20 → buy stop at its high during the next 5m bar only, stop at its low − 0.02 ATR,
  target rr R; mirror short. a (25 / 30) × rr (1 / 2), ≤ 2 trades/day. (4)
- `s_anti` — %K = SMA4 of raw stochastic(7), %D = SMA10 of %K, on tf (5 / 15) minute RTH bars, 10:00-15:00: %D rising, %K[-1] < %K[-2],
  %K[-1] < %D[-1], %K > %K[-1] → long at the next bar open (mirror short); stop beyond the last 3 bars' extreme + 0.02 ATR; exit
  after 3 bars, or (variant) at 1 R / 3 bars. ≤ 3 trades/day. (4)
- `s_pinball` — LBR/RSI = 3-period RSI (simple averages) of the daily RTH-close change series' change; prior value < th → buy stop
  at the 09:30-10:30 high, 10:30-15:00; > 100 − th → sell stop at the low; stop the other side of the first hour; flat 15:55.
  th (30 / 20). (2)
- `s_hour_sweep` — RTH hours starting 11:00-15:00 (exit by 15:55): the hour opens inside the previous hour's range; the first
  minute that trades beyond prev high + s × prev range (prev low − …) → fade at the next minute's open; stop entry ± 0.5 × prev
  range; exit at the hour's end, or (variant) target = the hour's open. s (0.1 / 0.25) × exit (2). (4)

Gates for scratch families (as rounds 1-2): R1 screen = best variant net > 0; R3 controls (400 seeds) random direction and
random day (same month, same clock times, the rule's direction) — only run when R2 and R9 do not already FAIL; R6 = the same
on ES nets > 0; R7 = round 1's 5-of-7 rule. Nothing is re-tuned after the run. Any RESEARCH-READY non-family result → 25K
payout sim (k25.py / passers.py machinery) alone and next to the plan.

## Results (appended after the run)
Run 2026-11-02 (scratchpad mass/practitioner/: el/ = edge_lab full-history reports, sim/ = scratch trades + summaries,
m2sim.py, siminputs.py, score.sh, readiness/scorecard.md). 26 variants as registered, nothing re-run or re-tuned.
Readiness v2 (walk-forward 2011-24, today's cost):

| idea | edge_lab / sim verdict | n 2011-24 (/yr) | PF | R/trade | t | eras 11-15 / 16-20 / 21-24 (R) | holdout 2025-26 | level (first failing gates) |
|---|---|---|---|---|---|---|---|---|
| m2_20gapbar | FAIL robustness (2023-26 era −2.76 pts/trade); controls PASS 99-100 % | 966 (69) | 1.12 | +0.063 | 1.6 | −0.01 / +0.07 / +0.11 | 132, PF 0.97, +0.02 R | NOT READY — R2 R4 R5 R7 R9 |
| m2_magapbar | FAIL screen — 4 trades in 16 years (a bar wholly beyond EMA20 right after 20 closes on the other side is near-impossible on 5m) | 0 | — | — | — | — | 0 | NOT READY — R1 … |
| m2_turtle_soup | FAIL screen (every variant −0.9…−1.1 pts/trade, t −2.1…−3.6) | 939 | 0.84 | −0.127 | −2.3 | 0 / −0.16 / −0.12 | 234, −0.19 R | NOT READY — R1 R2 R3 … |
| s_holy_grail | screen + (a25 rr2 +1.3 pts in-sample); WF −8.5 pts/trade | 138 (10) | 1.26 | −0.007 | 1.1 | +0.26 / −0.06 / +0.00 | 23, PF 0.16, −0.53 R, t −2.2 | NOT READY — R2 R4 R7 R8 R9 |
| s_anti | every variant negative | 1,396 | 0.92 | −0.041 | −1.2 | 0 / −0.03 / −0.05 | 241, +0.04 R | NOT READY — R1 R2 … |
| s_pinball | WF +8.5 pts/trade, ES walk-forward −335 pts | 463 (34) | 1.24 | +0.079 | 1.8 | +0.02 / +0.13 / +0.06 | 50, PF 2.07, +0.06 R, t 1.9 | NOT READY — R2 (0.079 < 0.08 R) R6 R9 |
| s_hour_sweep | every variant −0.8…−0.9 pts/trade | 1,642 | 0.93 | −0.034 | −1.2 | 0 / −0.03 / −0.04 | 951, −0.03 R | NOT READY — R1 R2 … |

**Nothing is RESEARCH-READY → no 25K simulation run.** Notes, NOT trade rules:
- s_pinball is the closest miss and it is mostly the known weak-day family: the LONG side (prior LBR/RSI oversold → buy the
  first-hour high) carries it (+0.05 ATR/trade vs +0.01-0.03 short), ES is negative, t 1.8. Not re-specified.
- m2_20gapbar beats all three controls but its edge sits in 2018 / 2021-22 (5 of 15 calendar years positive in edge_lab's
  points) and the latest era is negative.
- s_hour_sweep: the TradingView "returns to the hour open 60-70 %" statistic does not survive a stop and cost — fading
  hourly sweeps loses on NQ and ES in every variant.
- Sim families are marked R8 "seen" by the round-1 sim_inputs convention (sealed = 0) although they were pre-registered before
  any 2025-26 look; it changes no level.
