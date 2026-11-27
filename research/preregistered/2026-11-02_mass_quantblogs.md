# 2026-11-02 — Mass web search, lane "quant blogs" (prefix m6)

Written BEFORE any run. Lane: quant blogs / newsletters / prop-firm write-ups (QuantPedia, Alpha Architect, Robot Wealth,
Quantocracy, Hudson & Thames, Ernie Chan, Kevin Davey, Concretum, QuantifiedStrategies, QuantRocket, Unger Academy, Topstep
coaching blog, marketcalls) for (a) new intraday NQ entries and (b) exit / trade-management changes on the setups we trade.
Everything already in research/README.md is listed and not re-run. Specs `research/ideas/m6_*.json`, cut at 2024-12-31
(2025-01 → 2026-10 holdout sealed for the entry ideas; the exit tests reuse an entry that was already seen through 2026 —
their holdout is *seen*). Pass = readiness standard v2 R1-R9 (docs/readiness_standard.md) = RESEARCH-READY. NQ, confirm ES.
Runs: `build-exp/edge_lab run … --trades --threads 2` on `__full` copies (no `to`), then research/programs/readiness.cpp,
exactly as rounds 1-2. Nothing re-run or re-tuned after the first look.

## (a) Entry candidates

| # | source | rule | in ledger? |
|---|---|---|---|
| 1 | QuantifiedStrategies, "Intraday trading strategies backtest" (https://quantifiedstrategies.substack.com/p/intraday-trading-strategies-backtest) | hourly bars: third lower high AND lower low in a row → buy at 10:30 NY, sell 16:00 | NO (weak-day long is a PRIOR-day condition; 5m RSI-2 dip is a different trigger) → `m6_qs_3ll` |
| 2 | Unger Academy, "2 strategies to exploit the downtrends in Nasdaq" (https://ungeracademy.com/blog/2-strategies-to-exploit-the-downtrends-in-nasdaq-simple-rules-great-performance) | from 11:00 Chicago (12:00 ET): long on a break of yesterday's high − 10 pts, short on a break of yesterday's low + 35 pts, flat by the close | PARTLY (PDH/PDL break-and-hold 30 min FAIL controls; afternoon-only timing + the asymmetric offsets are new) → `m6_unger_pdx` |
| 3 | QuantRocket "first-last" tutorial of Gao-Han-Li-Zhou (https://www.quantrocket.com/codeload/first-last/first_last/Introduction.ipynb.html) | first half hour AND penultimate half hour same sign → trade 15:30-16:00, only when VIX ≥ 20 | PARTLY (`half_hour_last` = first half hour only, no VIX gate; `last_hour`) — the two-signal + VIX version is new → `m6_qr_gao_vix` |
| 4 | Unger Academy, "Nasdaq trading: exploit uptrends and downtrends" (https://ungeracademy.com/?p=6771) — trend: up ≥ 6 × ATR from the open → join | | YES in effect (the opening-move / 10:00-momentum family) — not run |
| 5 | Same page — countertrend: false break of yesterday's high/low, fade | | YES (fade first PDH/PDL break, level sweep-and-reclaim fades FAIL) — not run |
| 6 | Rogue Quant, "one-hour edge in the S&P" — first hour sign → hold to close | | YES (known family: go with the morning move) — not run |
| 7 | Chan, "Momentum strategies" (https://epchan.blogspot.com/2011/03/momentum-strategies.html) opening-gap momentum | | YES (gap-go / gap family) — not run |
| 8 | Chan / QuantRocket leveraged-ETF late-day rebalance | | YES (Test A `x23_letf_close_1545`, NOT READY) — not run |
| 9 | Concretum noise-band momentum (Zarattini-Aziz-Barbon) | | YES (`noise_band_momentum`) — not run |
| 10 | marketcalls 1-min ES volatility-scaled scalping | | YES in effect (1-minute scalps lose to the cost every way in the ledger) — only its target idea is tested, as exit X8 |

Variants: m6_qs_3ll stop 0 / 0.5 ATR (2); m6_unger_pdx (a, b) ∈ {0.1, 0} × {0.35, 0} ATR (published 10 / 35 pts ≈ 0.1 / 0.35 of
2018's ATR), stop 0.25 ATR, scan 5m 12:00-15:00, flat 15:55 (4); m6_qr_gao_vix VIX floor 20 / none, no stop, flat 15:59 (2). 8 variants.

## (b) Exit / trade-management candidates

Where tested: the 25K plan's eval legs (path×direction pair, cascade, weak-day long) already have the full edge_lab exits run
and the ledger's management tests — not re-run: so_cascade exits (vwap_stall PASS on its own), pdm_gap/pdm_mom exits FAIL, weak-day
exits FAIL, cascade pyramid FAIL, cascade trail-after-1R FAIL, break-even +0.5/+1R and flat 12:00/13:30 on the cascade (book
management) not adopted, scale-out 0.25-1R (consistency) not adopted, hw_* target/stop grid. The FUNDED leg — the gap retest at
0.75R, stop 0.35 ATR (spec hw_gap_or_retest_rr075_s1, 25K plan since 2026-11-02 night 2) — has had none of these, and the first
payout is earned in the funded phase. So every exit below is tested on exactly that entry (same scan, same 0.35 ATR stop):

| # | source | exit | spec |
|---|---|---|---|
| X0 | — | reference: the funded leg as traded (target 0.75R, flat 15:55) | `m6_gr_base` |
| X1 | Kevin Davey (Entry and Exit, exits tested separately), Robot Wealth / utradealgos time-based exits | time stop 30 / 60 / 120 min | `m6_gr_tstop30/60/120` |
| X2 | Topstep coaching blog ("only move a stop to protect profit") | stop → entry once +0.5R | `m6_gr_be05` |
| X3 | Concretum / Maróy "ladder" exit; Topstep scaling out with several contracts | half at +0.5R, rest to +1R, stop → entry after the first half | `m6_gr_ladder` |
| X4 | Chan ("stop but no profit target for momentum") | half at +0.75R, runner to 15:55, stop → entry | `m6_gr_ladder_run` |
| X5 | pyramiding on confirmation (Topstep / turtle-style adds) | add a unit at +0.5R, both stops → entry, both out at +1.25R | `m6_gr_pyr` |
| X6 | marketcalls volatility-forecast target | target 1R when VIX percentile ≥ 0.5, else 0.5R | `m6_gr_voltgt` |
| X7 | Concretum VWAP trailing stop, Chan runner, LeBeau chandelier/trail, Davey stall | edge_lab's 15 thesis exits (vwap / open / stall / runners / 15m trail / flow / mext / liq / orbt …) with its own random-timing twin (≥ 99 % of 200 seeds), eras and prop gates | `edge_lab exits` on `m6_gr_base` |
| — | Topstep coach "after 30 minutes move the stop to break-even if in profit" | | NOT expressible in edge_lab (time-conditioned break-even) — not run |

PASS for an exit (fixed now): the variant beats `m6_gr_base` per trade (R and points) on the same walk-forward window, is not
worse in 2 of the 3 readiness eras incl. 2021-24, survives its own readiness v2 R1-R9 (controls run on the managed path), AND
improves the 25K account model (passers.py machinery: eval plan 4/4/4, funded leg 2 MNQ → variant 2 MNQ) on median months to
first payout or % paid ≤ 3 months without raising the blow-up rate. Partial / pyramid results are scored per unit as edge_lab
writes them (partial = average of halves at the same total size; pyramid = sum of two units, so its funded size is compared at
equal maximum risk too: base 2 MNQ vs pyramid 1+1). A passer then also needs an other-day random-timing twin check in scratch
(the exit applied to the same direction / stop on another day's same minute, 200 seeds, improvement ≥ the twins' in ≥ 95 %)
before it is called an edge of the exit rather than a payoff-shape effect.

Any RESEARCH-READY entry idea that is not the known family → the 25K model as rounds 1-2 (alone, eval add, funded add / instead).

## Results (appended after the run)
Run 2026-11-02 (scratchpad mass/quantblogs/: el/ = edge_lab full-history reports, ex/ = edge_lab exits on m6_gr_base, ready/ =
readiness v2 scorecard, xsim.py = exit re-sim (reproduces edge_lab's base / ladder_run / pyr trades 1004/1004 to 0.01 pt and the
facility's open_run +11.05 → +11.07 pts), k25x.py = 25K model). 8 entry + 9 exit specs as registered; nothing re-run or re-tuned.
Note: the scorecard marks the m6_gr_* holdout "sealed" — it is SEEN (the gap retest entry was chosen with 2025-26 visible).

Entries (readiness v2, walk-forward 2011-24, today's cost):

| idea | edge_lab | n 2011-24 | PF | R/trade | t | holdout 2025-26 | controls dir/time/day | level (first failing gates) |
|---|---|---|---|---|---|---|---|---|
| m6_qs_3ll (3 falling hourly bars → long 10:30) | FAIL screen | 121 (9/yr) | 0.73 | −0.122 | −1.3 | 2 trades | 0.02/0.17/0.01 | NOT READY — R1 R2 R3 R4 R5 R7 R8 R9 |
| m6_unger_pdx (afternoon break of yesterday's extreme) | FAIL walk-forward | 424 (30/yr) | 0.66 | −0.178 | −3.6 | 73, −0.04 R | 0.14/0.12/0.00 | NOT READY — R2 R3 R4 R5 R6 R7 R9 |
| m6_qr_gao_vix (first + penultimate half hour, VIX ≥ 20) | FAIL screen | 306 (22/yr) | 0.88 | −0.019 | −0.8 | 0 | 0.51/0.44/0.56 | NOT READY — R1 … R9 |

Exits on the funded gap retest (same 1,710 entries 2010-26; dR = change in R/trade at today's size + cost vs the 0.75R base,
other-day random-timing twins on the plan's 1,004 days, 200 seeds; 25K = eval 4/4/4 + this funded leg, passers.py machinery,
reference 1.6 mo median / 83 % ≤ 3 mo / $2,655 (base re-simulated: 1.6 / 84 % / $2,377)):

| exit | readiness v2 | WF R/trade | dR vs base (all / 2025-26) | twin | 25K median first payout, ≤ 3 mo |
|---|---|---|---|---|---|
| base 0.75R (reference) | NOT READY (R2 +0.079 R, R3/R9 WARN) | +0.079 | — | — | 1.6 mo, 84 % |
| time stop 30 / 60 / 120 min | NOT READY (R2, R9; 60 also R4) | +0.029 / +0.034 / +0.042 | −0.027 / −0.016 / −0.019 (worse) | — | not run (worse per trade) |
| break-even at +0.5R | NOT READY (R2) | +0.067 | −0.001 | — | not run |
| ladder ½ at 0.5R, ½ to 1R | NOT READY (R2) | +0.069 | −0.003 (win 68 %) | — | not run |
| ladder ½ at 0.75R + runner (Chan) | RESEARCH-READY (t 3.7) | +0.106 | +0.045 / −0.014 | 96 % | 3.1 mo, 48 % (3 MNQ 3.3, 43 %) — SLOWER |
| pyramid +1 at 0.5R, both out 1.25R | RESEARCH-READY (t 3.8) | +0.143 | +0.097 / −0.000 | 100 % | 2.9 mo, 52 % at 2+2; 2.8 mo, 55 % at 1+1 — SLOWER |
| VIX-percentile target 0.5 / 1R | NOT READY (R2) | +0.078 | −0.000 | — | not run |
| edge_lab exits: open_run PASS, trail_path PASS, 13 others FAIL | — | open_run +11.05 pts vs +5.47 | +0.111 / +0.006 | 98.5 % | open_run 5.4 mo, 25 % (3 MNQ 5.1, 24 %) — MUCH SLOWER |

**No exit speeds the 25K plan.** Every exit that raises R on the funded leg (runner, pyramid, open-runner) does it by fewer, bigger
winning days, and the funded payout rule (5 days, best day ≤ 35 % of the cycle) pays steady small wins first: median first payout
1.6 → 2.8-5.4 months. Exits that keep the small target (time stops, break-even, ladders, VIX-scaled target) lower R. The two
RESEARCH-READY rows are the gap-retest family itself with a different exit, not new edges; they say the 0.75R target gives up R
(already known: hw_* grid, gap_or_retest open_run PASS 2026-10) in exchange for payout speed — which is the trade the plan made on
purpose. Nothing adopted; no new entry idea survived.
