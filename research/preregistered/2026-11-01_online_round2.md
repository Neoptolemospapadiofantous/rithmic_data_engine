# 2026-11-01 — Online search, round 2: published NQ/QQQ rules re-tested as written (founder: "keep searching online")

Written BEFORE any run. Sources read today and what each gives us:

| source | what it claims | testable here? |
|---|---|---|
| Mesfin, arXiv 2605.04004 v3 (Sep 2026), "Structural limits of OHLCV intraday momentum signals in MNQ" | 14 OHLCV families on MNQ 5-min 2021-25 ALL FAIL (ORB long/short/pullback, Asia expansion — actively wrong, T −11.5 —, Asia liquidity-grab fade, gap-fill fade, volume spike / dry-up, VVG classifier, event-day trend, gold OU). Gross edge of single-bar OHLCV signals sits under the 2-pt MNQ friction. Two GMM-regime "positive controls" PASS walk-forward: **RTH Confluence** (OOS T 3.11, +11.82 pts, N 196; 53+ parameter combos searched first) and **London Signal B** (OOS T 4.30, +4.09 pts, N 247; a ONE-bar delay flips the sign to T −2.78) | yes — both rules are in its Appendix A; proxies below |
| Mesfin, arXiv 2605.11423 (VVG classifier) | gap + first-30-min return + first-bar volume all top-tercile → 4.4 % of days; 77.6 % reverse from the intraday peak; no directional rule passes (best T 1.46) | this is our conviction-score family seen from the other side; no new rule |
| Zarattini & Aziz 2023, "Can day trading really be profitable?" (SSRN 4416622; rules via CXO Advisory) | QQQ 5-min ORB: first 5-min candle's direction, enter at 09:35, stop at the candle's far side, target 10R or the close, 1 % risk, 4× leverage, commission only → +1,484 % 2016-23 | yes — spec `orb5_zar`; an independent CFD replication (mql5 776235, 2015-26, 5 indices) reproduces the gross +0.13 R on NQ and finds **+0.002 R net** |
| Zarattini & Aziz 2023, "VWAP: the holy grail" (SSRN 4631351) | long above VWAP / short below on QQQ/TQQQ 2018-23, Sharpe 2.1 | rules not public (SSRN 403, summaries only) — NOT run; our 2026-10-31 VWAP window / direction tests cover the shape |
| NY Fed, Boyarchenko-Larsen-Whelan, "The disappearing overnight drift" (Jul 2026) | the 02:00-03:00 ET drift in ES is flat 2021-25 | already consistent with our overnight tests; nothing new to run |
| QuantConnect replication of Gao et al. intraday ETF momentum | lower returns than the paper, Sharpe < benchmark 2015-20 | matches our 2026-10-31 last-half-hour FAIL |

## Tests

### A. `orb5_zar` (edge_lab, NQ, confirm ES, 2010-07 → 2024-12, holdout 2025-26 reported)
At 09:35 ET: direction = sign of the first 5-minute candle (close − open, skip a doji); enter at the 09:35 open; stop = the candle's
far side (`srng 1`) or, the paper's TQQQ variant, 0.05 × ATR (`srng 0, stopk 0.05`); target 10R or none (`rr 10 / 0`); flat 15:55.
Four variants, no other knobs. The replication's "minimum risk ≥ 2 × cost" filter is NOT added (the paper has none).
**PASS** = edge_lab PASS (screen → walk-forward → controls → robustness). Expected from the replication: gross > 0, net ≈ 0.

### B. London Signal B proxy (research/programs/mesfin_gmm.py, NQ 1m cache, 15-minute bars 03:00-08:30 ET)
Features per completed 15-min bar, rolling z-scored (200 bars): ATR ratio (20-bar range mean / its 1-year median), volume z (50 bars),
close position in the bar, 15-min return, directional consistency (share of the last 4 bars closing the same way). GMM 3 components,
**refit every 1 January on all earlier years only**, mapping: R1 = the component with the highest mean vol z (extreme volatility); of the
other two, R2 = the higher mean return (bullish drift), R0 = the other (bearish chop) — the author's two-step heuristic. Signal: bar
closes in R2, previous bar R0, and no R1 in the two bars before that → long at the next 15-min bar's open; exit 60 min later or 08:30;
stop 20 pts × (daily ATR / 300) (20 pts fixed in the paper on MNQ 2022-25, daily ATR ≈ 300 then). Cost 1.5 pts × (daily ATR / 441)
per round trip. Also reported: the literal fixed-20-pt stop on 2022-25; a ONE-bar delay (the paper says this flips the sign).

### C. RTH Confluence proxy (same program, 5-minute bars 09:30-16:00 ET)
Features: ATR ratio (20-bar 1-min ATR / its 1-year median), volume z (50 bars), close position, 5-min return. GMM 3 components, refit
every January on earlier years, mapped by ascending ATR ratio (R0 low activity, R1 active flow, R2 extreme). Gates on a completed bar:
label R1, rolling 200-bar P(R1→R2) > 0.15 (first-order transition counts on prior bars), volume z > 0.5. Entry: LONG only, on a
pullback of 2.42 × ATR20(1m) below the signal bar's close within 6 bars (the paper's 25 pts at ATR_ratio 1 = 25/10.34 ATR units),
at the next bar's open; exit at bar 13 from the signal bar or 15:55; stop 7.74 × ATR20(1m) below the entry (80/10.34). Cost as in B.

### Pass rule for B and C (fixed now)
Trades 2012-24 (the first GMM fit uses 2010-11): mean net > 0, t ≥ 2.0, positive in ≥ 2 of 3 eras (2012-18 / 2019-24 / 2025-26)
INCLUDING 2025-26, and beats a shuffled-regime-label control (labels permuted within each year, same trade count, 200 seeds) in ≥ 95 %.
Delay check for B: a one-bar delay must NOT flip the sign (if it does, the edge is a bar-boundary artefact and B fails whatever the t).
Anything else is FAIL. These are proxies: a FAIL says the published rule does not transfer to NQ 1-minute data 2012-26 with honest
yearly refits, not that the author's exact pipeline is wrong.

## Results (run 2026-11-01; scratchpad orb5_zar.log, mesfin_gmm.log; data/edge_lab/reports/orb5_zar.md)
**A. `orb5_zar` FAIL at CONTROLS** — walk-forward 2,504 trades, +1.63 pts/trade net, PF 1.12, t 1.47, win 17 % (10R or hold); beats
random direction in only 90 % (need 95), random day 60 %; latest era 2023-26 **−1.89 pts/trade**, ES does not confirm (−369 pts), one
bar late −160. Years: 2022 +2,032 pts, 2023 −1,670. Exactly the independent replication's reading: the first candle carries a little
direction (gross +2.63), about the size of the cost. Best in-sample variant = stop at the candle's far side, NO target (+1.54), the
paper's 10R target adds nothing (+1.52); the 0.05-ATR stop with 10R is ≈ 0 (+0.11).
**B. London Signal B proxy FAIL** — 8,482 trades (530/yr; the paper had ~80/yr, so its "clean transition" is rarer than this proxy's),
−0.30 pts/trade 2012-24 (t −2.10), 2025-26 −3.13 on 771. The one-bar delay does NOT flip the sign here (−0.04 → −2.63 in 2025-26),
and the literal 20-pt stop on 2022-26 is −0.57 / −3.23. Beats the shuffled-label control 100 % only because buying any London bar
loses more — the regime adds information, not a profitable trade. Not tuned further (that would be a search, not a replication).
**C. RTH Confluence proxy FAIL** — 1,466 trades, −0.22 pts/trade 2012-24 (t −0.24), eras −0.41 / +0.05 / +0.52 (33 trades). The
ascending-ATR regime mapping is unstable with yearly refits (the "active flow" component holds 1–34 % of bars depending on the year);
the paper's own fixed 2022 fit and 53-combination search are what produce its T 3.11, as its limitations section says.
**Reading:** nothing from this round transfers to NQ 2012-26 under honest walk-forward. The 2026 MNQ paper's main result — single-bar
OHLCV signals have gross edge below friction — matches what this repo has found since 2026-10-16; its passing signals rest on a
fixed in-sample regime model and a parameter search, and a yearly-refit proxy does not reproduce them.
