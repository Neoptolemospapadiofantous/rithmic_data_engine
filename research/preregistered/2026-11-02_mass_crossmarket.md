# 2026-11-02 — Mass web search, lane CROSSMARKET (prefix m5): lead-lag and cross-asset signals for NQ intraday

Written BEFORE any run. Founder goal: a faster first payout on the Tradeify Growth 25K (flat by 16:45 ET, NQ/MNQ only).
Pass = readiness standard v2 R1-R9 (docs/readiness_standard.md) = RESEARCH-READY. Specs cut at 2024-12-31 (2025-01 → 2026-10
holdout sealed). NQ, confirm ES. Run with build-exp/edge_lab, THREADS=2.

## Already in the ledger — NOT re-run
BTC weekend → Monday / Sunday night (btc_weekend_*), BTC overnight lead + agree/disagree filters (tb_btc_*), BTC catch-up at
09:30 (nf_xm_btc_catchup), the NQ arsenal on BTC; NQ−ES spread from the open: diverge/fade (nq_es_diverge, nf_xm_rs_fade),
follow (nq_es_follow, nf_xm_rs_follow = the 10:00 momentum family), leader at 10:30 (ldr_es), ES leads from the open
(nf_xm_es_lead); Nikkei / DAX / FTSE session direction + Nikkei-agree filter + Europe close continuation (2026-11-01 cross
market); VIX term structure as a cascade / weak-day / gap filter (cascade_ts_*, nf_vts_*, vx_*_vts*); 10-year yield move
day (bond_shock_day, nf_macro_y10_open/rehedge), dollar day (nf_macro_usd_rehedge, weak_day_usd), VVIX / SKEW filters; ES
confirmation on flags (flag_es_dollar).

## Data
Owned: NQ + ES 1m (edge_lab cache), VIX / VIX3M (data/regime). Downloaded (free, daily, read-only, scratch only):
Yahoo chart API adjusted closes SOXX, QQQ, HYG, IEF, IWM, HG=F (copper), GC=F (gold); FRED T10Y2Y (2s10s curve).
The daily signals reach edge_lab through a PRIVATE data dir (/tmp/claude-1000/-home-theone-Desktop-rithmic-engine/3d7e1788-4e69-4881-b60d-10a32b74765f/scratchpad/mass/crossmarket/data: symlinks to the cache + its own
macro.csv) whose macro columns are REPLACED (loader gives each day the last observation dated strictly BEFORE it — no
look-ahead):

| edge_lab var | holds (in my data dir only) |
|---|---|
| y10 | 1000 + prior day SOXX % return − QQQ % return (semis leadership) |
| y2 | 1000 + prior day HYG % − IEF % (credit vs Treasuries) |
| usdc | prior day change of the 2s10s Treasury curve in bp (via a synthetic index in the usd column) |
| vvix | 1000 + prior day IWM % − QQQ % (small caps vs tech) |
| skew | 1000 + prior day copper % − gold % (front futures) |

The +1000 offset plus a guard (y10 > 500 / y2 > 500 / vvix > 500 / skew > 500) makes these specs TRADE NOTHING on the
standard cache (real yields / VVIX / SKEW never exceed 500), so a later `readiness.sh --all` cannot score them on the wrong
data. To reproduce: `build-exp/edge_lab run research/ideas/m5_x.json --data <that dir>`.
Thresholds = the 67th / 80th percentile of |signal| over 2010-07 → 2024-12 (semis 0.8 / 1.1 %, credit 0.48 / 0.68 %,
small 0.7 / 1.0 %, copper-gold 1.2 / 1.7 %, curve 3 / 4 bp) — set from the distribution, not from results.

## Candidates (source → rule)

| # | id | source | hypothesis / exact rule | variants |
|---|---|---|---|---|
| 1 | m5_semis_lead | Market commentary on SOX as NQ's leading sector (NASDAQ SOX research https://indexes.NASDAQomx.com/docs/SOX_Research.pdf ; stock3 2026 "Halbleiter oft Vorläufer des Nasdaq 100"; Wagner Daily 2002/2005) | semis' outperformance over QQQ yesterday is risk appetite that continues: 09:35, \|SOXX−QQQ\| ≥ k → trade NQ sign(SOXX−QQQ); stop s·ATR, no target, flat 15:55. k 0.8/1.1, s 0.35/0.5 | 4 |
| 2 | m5_credit_lead | Credit-equity lead-lag (Garman, J. Asset Mgmt 2002 https://ideas.repec.org/a/pal/assmgt/v3y2002i3d10.1057_palgrave.jam.2240077.html ; CXO HY spread vs SPY https://www.cxoadvisory.com/equity-premium/high-yield-bond-spread-and-stock-market-returns) | junk bonds beating Treasuries = risk-on that equities follow next day: \|HYG−IEF\| ≥ k → sign(HYG−IEF); k 0.48/0.68, s 0.35/0.5 | 4 |
| 3 | m5_small_rotation | RTY vs NQ divergence as an intraday risk/rotation gauge (NexusFi relative-strength guide https://nexusfi.com/a/strategies/relative-strength-analysis-futures-day-trading ; CME/Iuorio "Russell 2000 the optimism trade") | a big small-caps-over-tech day is rotation OUT of tech that continues: \|IWM−QQQ\| ≥ k → trade NQ −sign(IWM−QQQ); k 0.7/1.0, s 0.35/0.5 | 4 |
| 4 | m5_cugold | Copper/gold ratio as risk-on gauge (SentimenTrader https://www.sentimentrader.com/blog/copper-vs-gold-relative-ratio-risk-on-signal/) | a big copper-over-gold day is risk-on that NQ follows: \|HG−GC\| ≥ k → sign(HG−GC); k 1.2/1.7, s 0.35/0.5 | 4 |
| 5 | m5_curve_steep | Duration channel: long-duration tech hurt by steepening (same logic as the failed y10 day, but the CURVE, not the level) | \|Δ 2s10s\| ≥ b bp → trade NQ −sign(Δ); b 3/4, s 0.35/0.5 | 4 |
| 6 | m5_on_relgap | Index-futures relative overnight move (no direct study found; adjacent: Yu-Rentzler-Wolf JOIM 2005 overnight reversal; our nf_xm_rs_follow at 10:00 PASSED as follow) | NQ's overnight residual vs ES carries NQ-specific news (earnings, tech flows) that continues in cash: 09:31, !rollwin, r = (px/pc − 1) − 1.2·xr (xr = ES return since NQ's prior close), \|r\| ≥ k → sign(r); k 0.002/0.004, s 0.35/0.5 | 4 |
| 7 | m5_es_impulse | ES-leads-NQ microstructure lead-lag (index arbitrage; NexusFi intraday RS) | on a completed 5m bar 10:00-15:00, ES moved ≥ k own-ATR in the last 5 min while NQ moved < 0.3× that in the same direction → NQ catches up: dir sign(Δxs); stop s·ATR, target 1R, max 20 bars, flat 15:55. k 0.08/0.12, s 0.1/0.15 | 4 |
| 8 | m5_vts_day | VIX term-structure inversion = forced de-risking that mean-reverts (Simon & Campasano 2014 VIX futures basis; practitioner VIX/VIX3M regime) | standalone (no weak-close condition): vts ≥ v → long 09:35 → 15:55; v 0.95/1.0, stop 0 (none) / 0.5 ATR | 4 |

Total 32 variants. Expected overlap: #8 is the known fear / weak-day long family (only run because the standalone form is not in
the ledger); #6 may be the opening-move family. A PASS that is one of those is reported as such, not as new.

## PASS meaning
RESEARCH-READY under v2 (R1-R9) on the full-history readiness run, AND not the known family. Then: the 25K payout simulation
the way round 1 / passers were run, compared with ≈ 2.0 months median first payout. A FAIL is final — no re-tuning.

## Results (appended after the run)
Run 2026-11-02 ~17:20 Cyprus, as registered (32 variants, nothing re-run or re-tuned). In-sample edge_lab (2010-07 → 2024-12,
`--data /tmp/claude-1000/-home-theone-Desktop-rithmic-engine/3d7e1788-4e69-4881-b60d-10a32b74765f/scratchpad/mass/crossmarket/data`) in /tmp/claude-1000/-home-theone-Desktop-rithmic-engine/3d7e1788-4e69-4881-b60d-10a32b74765f/scratchpad/mass/crossmarket/el/; readiness v2 full history in /tmp/claude-1000/-home-theone-Desktop-rithmic-engine/3d7e1788-4e69-4881-b60d-10a32b74765f/scratchpad/mass/crossmarket/ready/ (scorecard.md; scripts/readiness.sh copied as rd.sh with
the 8 ids and EDGE_LAB_BIN = a wrapper adding --data).

| idea | edge_lab (in-sample) | WF n 2011-24 (/yr) | PF | R/trade | t | eras 11-15/16-20/21-24 (R) | holdout 2025-26 | controls dir/time/day | readiness (first failing gates) |
|---|---|---|---|---|---|---|---|---|---|
| m5_semis_lead | FAIL screen (−0.31) | 612 (44) | 1.02 | +0.022 | 0.2 | +0.08/−0.24/+0.07 | WF stood aside (0) | 0.48/0.94/0.12 | NOT READY — R1 R2 R3 R4 R5 |
| m5_credit_lead | FAIL screen (−4.15) | 510 (36) | 1.05 | +0.008 | 0.4 | +0.04/+0.02/−0.04 | 11, −0.25 R | 0.26/0.53/0.08 | NOT READY — R1 R2 R3 R4 R5 |
| m5_small_rotation | FAIL walk-forward | 532 (38) | 1.13 | +0.066 | 1.1 | +0.00/+0.06/+0.08 | 89, PF 0.64, −0.24 R, t −1.8 | 0.35/0.23/0.08 | NOT READY — R1 R2 R3 R6 R7 |
| m5_cugold | FAIL screen (−3.13) | 493 (35) | 0.97 | −0.023 | −0.3 | +0.05/−0.08/−0.10 | 48, −0.04 R | 0.04/0.17/0.00 | NOT READY — R1 R2 R3 R4 R5 |
| m5_curve_steep | FAIL screen (−2.35) | 467 (33) | 0.92 | −0.033 | −0.7 | +0.09/+0.06/−0.12 | 67, +0.06 R | 0.03/0.04/0.20 | NOT READY — R2 R3 R4 R5 |
| m5_on_relgap | FAIL controls (+7.33 WF, PF 1.20; time 60 %, day 45 %) | 605 (43) | 1.16 | +0.091 | 1.5 | −0.07/+0.22/+0.09 | 44, PF 0.85, −0.09 R | 0.85/0.40/0.69 | NOT READY — R3 R4 R6 R9 |
| m5_es_impulse | FAIL screen (−1.25) | 140 (10) | 0.66 | −0.169 | −2.2 | −0.19/−0.19/−0.14 | 12, −0.14 R | 0.06/0.06/0.07 | NOT READY — R1 R2 R3 R4 R5 |
| m5_vts_day | FAIL controls (dir 68 %) + prop fit 4 | 358 (26) | 0.99 | −0.004 | −0.1 | −0.06/−0.03/+0.11 | 63, PF 1.39, +0.17 R, t 1.0 | 0.81/0.90/1.00 | NOT READY — R2 R3 R4 R5 |

**Nothing is RESEARCH-READY → no 25K simulation run.** Notes, NOT trade rules:
- m5_on_relgap (the only one with a positive walk-forward) is NQ's volatility on big-relative-move days, not the direction:
  random-time and random-day twins in the same direction earn as much (in-sample +4,024 / +4,847 vs real +4,435). 2024 alone
  made +3,231 of +4,435 pts; holdout negative.
- m5_vts_day: random DAY 100 % but random DIRECTION 68-81 % — it is the long drift on fear days, i.e. the known weak-day / VIX
  family in a weaker form (as nf_vts_weak_day already found).
- m5_cugold and m5_curve_steep lose in the registered direction with random-direction ≤ 4 %, so the OPPOSITE sign looks
  "significant" in-sample (copper-over-gold → short NQ; steepening → long NQ). Post-hoc only — a flipped spec would be tuned
  on the data that judged it, and both have a negative or flat 2021-24 era in the registered direction anyway.
- Confirm-on-ES is structurally 0 trades for specs that use `pair: ES` (xs / xr on ES itself) — m5_on_relgap's robustness
  ran 6/7 without it.
