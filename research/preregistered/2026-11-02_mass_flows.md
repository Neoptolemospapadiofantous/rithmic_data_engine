# 2026-11-02 — Mass web search, lane FLOWS: forced / scheduled big-money flows (prefix m3)

Written BEFORE any run (founder: "go with the money" — ride flows that are forced by mandate or calendar). Shared brief:
the six-lane mass search of 2026-11-02. Pass = readiness standard v2 R1-R9 (docs/readiness_standard.md) = RESEARCH-READY.
Specs cut at 2024-12-31 (2025-01 → 2026-10 holdout sealed). NQ, confirm ES. No idea below is tuned after its run.

## Already in the ledger — skipped (not re-run)
month-end pension rebalance (month_end_rebalance, me_rebal, w2_mend_close incl. quarter-end and into-the-close), turn of month
(turn_of_month, cal_tom3), leveraged-ETF close rebalance (x23_letf_close_*, ta_letf_*), vol-target de-leverage next-morning short
(vol_target_delever), CTA 50/100/200-day MA cross (cta_cross_0930/1800), buyback window / blackout (bb_dip_open/black), opex week /
opex Friday / SOQ (opex_*, S3), VIX settlement Wednesday (S4), quarterly rebalance close (quad_close — NOT TESTABLE, the NQ.c.0
cache has no RTH bars on quarterly expiry Fridays; the same blocks the S&P quarterly rebalance and the Nasdaq-100 annual
reconstitution, both effective at the quad-witching close), earnings mornings on the cascade (cascade_earn), Treasury auctions (S7),
pre-/post-holiday, FOMC cycle.

## Not testable with owned data
- 0DTE-era intraday patterns (SpotGamma / Susquehanna desk notes: 0DTE flows fade the morning move; Vilkov, Frankfurt School):
  the regime exists only since 2022-05, so R2/R4 (2011-24) cannot be met by construction, and the mechanism needs options OI by
  strike (ledger: gamma_exposure NOT RUN). Not run.
- Nasdaq-100 special rebalance (July 2023) — one event. Dividend-reinvestment flows — no owned dividend calendar.
- Nasdaq-100 / S&P index rebalance closes — quad-witching Fridays missing from the cache (above).

## Candidates (source → hypothesis → rule)

| id | source | hypothesis (who is forced) | rule (variants) |
|---|---|---|---|
| m3_volctl_close | Barclays managed-volatility note in The Actuary 2016 (https://www.soa.org/49348d/globalassets/assets/library/newsletters/the-actuary-magazine/2016/february/act-2016-vol13-iss1-chandumont.pdf); Nomura vol-control notes via SpotGamma (https://spotgamma.com/nomura-september-update/) | vol-control funds de-lever after realised vol jumps — after a big move EITHER way — and execute near the close | edge_lab, the session after \|pret\| ≥ x ATR (x 1.0 / 1.5), short at T (14:00 / 15:30), stop 0.3 ATR, flat 15:59 (4) |
| m3_volctl_d2 | same (Barclays index rebalances on the SECOND business day after the trigger) | the rebalance lands two sessions after the big day | scratch, 2nd session after a \|move\| ≥ x ATR day (x 1.0 / 1.5), short T → 15:59, T 14:00 / 15:30, no stop (4) |
| m3_earn_gap | mega-cap earnings reaction coverage (NVDA, Reuters/FXEmpire, e.g. https://www.fxempire.com/forecasts/article/sp500-and-nasdaq-100-nvidias-7-implied-move-raises-stakes-for-us-stocks-today-1562128) | on a mega-cap reaction session the index gap is information + forced re-hedging of the stock's weight; it either keeps going (follow) or the overnight overshoot is unwound (fade) | edge_lab, `earn` && \|gap\| ≥ g ATR (g 0.2 / 0.4), s·sign(gap) (s +1 / −1) at 09:31, stop 0.5 ATR, flat 15:55 (4) |
| m3_earn_eve | same; de-risking / hedging into a scheduled mega-cap print | the session BEFORE the reaction session drifts (pre-announcement run-up or de-risking) | scratch, session before an `earn` session: long / short 09:30 → 15:55, long / short 14:00 → 15:59, no stop (4) |
| m3_payday | Ma & Pratt 2017 "Payday Anomaly: The Market Impact of Semi-Monthly Pay Periods" (SSRN, cited at https://de.tradingview.com/script/3gsu7i9I); payday-effect replication https://payday-effect.pages.dev/payday-effect/ | semi-monthly payroll on the 15th sends 401(k) contributions into equity funds; they are invested around settlement | scratch, long 09:30 → 15:55 on (a) the first session dated ≥ the 16th, (b) the first two such sessions, (c) sessions dated the 10th-15th (3) |
| m3_taxday | Cataldo, tax-payment liquidity effect (https://vtechworks.lib.vt.edu/items/25b99f78-0db1-4d93-8438-bf1c249fcddd) | corporate estimated-tax payments (Apr / Jun / Sep / Dec 15) drain cash from money funds / sweep accounts → equities weak | scratch, short 09:30 → 15:55 on the tax-date session (next session if closed) and on the session before (2) |
| m3_russell | Russell reconstitution literature (Madhavan FAJ 2003 https://rpc.cfainstitute.org/en/research/financial-analysts-journal/2003/the-russell-reconstitution-effect; BMLL closing-auction study https://www.bmlltech.com/news/market-insight/into-the-close-unpacking-u-s-closing-auction-dynamics-and-the-impact-of-the-russell-reconstitution) | recon day (4th Friday of June, effective at the close) pushes huge MOC flow; the afternoon move into the close either continues or reverses | scratch, recon day: follow / fade the 09:30 → 15:00 move from 15:00 to 15:59; long / short 09:30 → 15:55 (4). ~1 event a year: R2's n ≥ 150 cannot be met — reported for completeness |
| m3_cta_close | bank CTA trigger notes (JPM / BofA via https://www.risk.net/asset-management/5274121/fear-of-cta-sell-offs-could-trigger-wider-stampede) | daily-bar trend followers act when price crosses a closing-high / -low trigger and execute into the close | scratch, at T (15:00 / 15:30) price is beyond the max (min) of the prior N RTH closes (N 10 / 20, amended below) and the 09:30 open was not → with the break to 15:59, no stop (4) |
| m3_cta_next | same | the CTA adds the morning after a new 20-close extreme | edge_lab, prior close = a new 20-close high (p20 ≥ 0.999) → long, low (p20 ≤ 0.001) → short, 09:35, stop s ATR (0.3 / 0.5), flat 15:55 (2) |

31 variants. Scratch families use round 1's simulator (webideas/sims.py: 1-min NQ cache, full sessions only, entry at the open
of the decision bar, edge_lab trade-file format, cost 1.0 pt NQ / 0.35 ES raw, walk-forward = each month trades the variant best
over the previous 12 months, ES and 1-bar-late runs). Calendar dates are reconstructed from the trading-day list of the cache
(calendar day of month; Russell = fourth Friday of June). Controls (400 seeds) for a scratch family only if its R2 and R9 pass.
Any RESEARCH-READY idea that is not the known family → the 25K payout model (passers.py machinery).

## Results (appended after the run)
**Amendment before the scratch run (after the edge_lab run of the three specs, before ANY scratch family was run):** a check of
the 1-min cache showed the quarterly roll jump (first session after the expiry Friday) averages +0.34 ATR (carry; up to 2.5 ATR in
2023-26), so any cross-day comparison that spans a roll is biased. Scratch families therefore skip a signal whose cross-day window
contains a roll boundary, and m3_cta_close uses N 10 / 20 (not 20 / 50 — every 50-session window spans a roll). edge_lab's `p20`
(m3_cta_next) has the same exposure and `!rollwin` does not cover the post-expiry session; reported as a caveat, spec unchanged.

Run 2026-11-02 ~17:30 Cyprus (scratchpad mass/flows/: el/ = edge_lab in-sample + full-history reports, sim/ = scratch trades +
summary.json, sims3.py, inputs.tsv, readiness/scorecard.md). 30 variants as registered (cta_close amended before its run, see
above), nothing re-run or re-tuned. Readiness v2 (walk-forward 2011-24, today's cost, gross_pts as written):

| idea | edge_lab verdict (to 2024-12) | n 2011-24 (/yr) | PF | R/trade | t | eras 11-15 / 16-20 / 21-24 (R) | holdout 2025-26 | level (first failing gates) |
|---|---|---|---|---|---|---|---|---|
| m3_volctl_close | FAIL prop fit only (WF +4.23 pts, PF 1.33, controls 98/98/100 %, robust 7/7, ES +547) | 358 (26) | 1.26 | +0.081 | 1.6 | +0.19 / +0.05 / +0.06 | 32, PF 1.53, +0.15 R, sealed | NOT READY — R9 only (t 1.6 < 2.5) |
| m3_earn_gap | FAIL walk-forward (−12.5 pts) | 160 (11) | 0.75 | −0.141 | −1.5 | +0.03 / −0.39 / −0.05 | 16, +0.32 R | NOT READY — R2 R3 R4 R5 R6 R7 R9 |
| m3_cta_next | FAIL screen | 363 (26) | 0.89 | −0.054 | −0.9 | −0.26 / −0.16 / +0.04 | 0 (WF stood aside) | NOT READY — R1 … R9 |
| m3_volctl_d2 (scratch) | — | 387 (28) | 0.92 | −0.015 | −0.5 | −0.05 / −0.10 / +0.05 | 54, +0.12 R | NOT READY — R2 R4 R5 R9 |
| m3_earn_eve (scratch) | — | 292 (21) | 1.35 | +0.148 | 2.0 | +0.11 / +0.23 / +0.10 | 26, PF 0.67, −0.16 R | NOT READY — R9 (t 2.0); controls not run |
| m3_payday (scratch) | — | 408 (29) | 1.14 | +0.066 | 1.0 | +0.08 / +0.07 / +0.05 | 42, +0.06 R | NOT READY — R2 R9 (NQ long drift) |
| m3_taxday (scratch) | — | 40 (3) | 0.66 | −0.189 | −1.0 | | 3 | NOT READY — R2 R4 R5 R9 |
| m3_russell (scratch) | — | 13 (1) | 0.97 | −0.018 | −0.1 | | 1 | NOT READY — R2 (1 event/yr) R4 R9 |
| m3_cta_close (scratch) | — | 252 (18) | 1.22 | +0.029 | 1.2 | −0.01 / +0.08 / +0.01 | 35, PF 2.42, +0.18 R | NOT READY — R2 R4 R6 (ES −2.7) R9 |

**Nothing is RESEARCH-READY → no 25K simulation.** Notes, NOT trade rules: m3_volctl_close (short into the close the session after a
≥ 1 ATR day, either direction) clears every gate but strength — consistent with the vol-control story, plus a positive sealed holdout,
but t 1.6 on 26 trades a year cannot carry a 1,000-idea multiple-testing bar; forward-record candidate at most. m3_earn_eve's in-sample
edge is the short_day variant (session before a mega-cap print) and its holdout is negative. Scratch controls were not run (R9 fails
everywhere).
