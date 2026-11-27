# What are we missing? — four-lane project audit, 2026-11-03 (founder: "check all the project … why we can't find a proper strategy")

Four independent read-only reviewers (strategy space, test method, data, goal/account models). Their notes and quick-check scripts are in the
session scratchpad audit2/. Items marked ✔ were re-checked by hand before being written here.

## The short answer
1. **NQ intraday direction is saturated.** About 1,044 ideas (≈ 10,000 variants) have been tried. Everything that survives the honest bar is one
   family: the opening/gap direction (gap retest, opening cascade, 10:00 momentum). Other real effects are either smaller than the
   ≈ 1.35-1.5-pt round-trip cost, or their profit lives in a fat right tail that a prop-sized stop cuts off.
2. **The tests rarely pass fake edges, but they do reject small real ones.** A true +0.10 R edge at 50 trades a year passes R2-R9 about
   14 % of the time; at 20 trades a year about 2 %. Most of that power is lost by design: t ≥ 3 (R9) and the fixed 0.08 R floor (R2).
3. **The real block is the prop drawdown.** 96 of the 149 research-ready setups fail R11 risk fit: one setup at about Sharpe 1 cannot live
   inside a $2,000 trailing drawdown. That is a constraint of the venue, not a bug in the tests.
4. **The account numbers from last night were too optimistic** ✔ (daily-loss-limit bug, below).

## Bugs and data errors (fix first)
| # | what | effect | status |
|---|---|---|---|
| B1 ✔ | ~15 Python account sims use `p = max(p, -dll)`, keeping recoveries after the daily loss limit was hit; the executor and C++ payout_sim flatten at −DLL | Lucid Flex 50K × multi book, half edge, 2019-24: never paid 16 → **34 %**, EV +$703 → +$461; 5 staggered accounts median +$2,558 → **+$831**, losing 12 → **35 %** | correction written (payout_levers_flex.md, README, overnight summary); programs not patched yet |
| B2 | payout_sim.hpp: Growth trails intraday (official rule: end of day, DLL is a pause); Lucid $500 minimum checked on profit, not on the amount paid; the 90/10 split is taken off the balance instead of the cash | Growth too pessimistic; Lucid slightly off | founder's OK needed (C++ code) |
| B3 ✔ | NQ cache has **no September 2015** (raw file never downloaded); 2014-06-12/13 missing | ~21 sessions after the Aug-2015 crash missing; ATR chain reset | one Databento file |
| B4 ✔ | **2026-03-04 / 03-05 buy_volume = 0** with normal volume | any delta/flow rule reads them as 100 % selling (inside the holdout) | mask them |
| B5 | expiry week is the dying contract (volume 12-45 % of normal); expiry Thursday is in neither `rollwin` nor `postroll`; expiry Fridays have no RTH bars | volume features wrong on ~16 sessions/yr; quad-witching untestable | volume-rolled series or individual contracts |
| B6 ✔ (one) | one-off programs: level_entries.py:77 precedence slip (entries from 10:01, not 09:45); flat raw-point cost verdicts (web_ideas_3, smb_vwap_pullback); missing last bar booked as 0; gap-through stops filled at the stop; COT holiday-delayed reports a few days look-ahead | none flips a verdict seen so far (all failed far from the bar) | one shared cost/fill module + a validation harness |
| B7 | account sims: overlapping start windows → 2019-24 ≈ 24 independent quarters → ±20 points at 95 %; 2025 windows stitched across the 2026-03 → 09 data hole | "3/2 is best of 9", "Growth faster in 2025-26" are inside the noise | add block-bootstrap CIs; only act on ≥ 15-point gaps |

## Method changes the reviewers recommend (each is a change to the readiness standard → new version, founder's call)
- R11 (risk fit) on BOOKS of setups, not one setup at a time.
- R8 holdout: test for DECAY (holdout vs walk-forward), not just > 0. Example: gap retest walk-forward +0.147 R, holdout +0.023 R, still PASS.
- Holdout leak: R7 "latest era 2023-26 positive" and R1/plateau see 2025-26. Cut the edge_lab gates at 2024-12.
- R2 floor as a confidence bound; R9 by family-level multiple testing (counting ideas per family, not all 467).
- R6 (ES confirmation) as a WARN for NQ-only flows.
- Validate the 10:00 latency cost term (≈ 4.4 pts per MNQ in the model, from a replay) against live fills (measured all-in ≈ 1.3 pts). It may be what keeps killing 10:00 entries.
- Edge_lab era checks and walk-forward choice still use a flat 1.0-pt cost in each era's points (weights recent years).

## Untested or under-tested — ranked
1. **Fat-tail holds outside a prop account.** Weak close + VIX ≥ 20, held to the close: +0.122 ATR, t 3.0 (n 350); with a 0.35-ATR stop
   only t 1.3. The edge is real but a prop stop kills it. A venue decision (own account) — founder's call.
2. **Account objective searched directly.** Funded legs searched on P(day ≥ $150) and loss size (gap retest 0.75R was hand-picked);
   distance-to-target sizing (prop_dp: same speed, about half the ruin) never re-run on the multi book and not in the executor.
3. **Order flow over 13 years, not 3.** All flow ideas are capped at 2023+ NQ-only data, so they cannot pass R2/R4/R6/R8 by construction.
   Buying NQ + ES **trades** (aggressor side) 2010-2023 from Databento is the cheapest unlock (price it with metadata.get_cost first).
4. **Owned but unused:** the old bot's deep-book parquet (`bot/data/parquet/mbo_features_1m.parquet`, 100+ L1-L10 features 2023-26) as a
   take/skip on signals that already pass; MBO sweeps/icebergs outside 09:30-09:59; Lighter QQQ/SPX perps as a weekend NQ proxy (needs
   more recording).
5. **Time-of-day grid conditioned on the pre-open state** (gap sign × VIX change × weak close), luck bar over all ~8k cells.
6. **Late-day forced-flow family scored as ONE hypothesis** (14:00 continuation, volctl close, LETF 15:45, late_hv_pool — each fails R9 alone).
7. **Loud-day OCO bracket re-spec** (missed the control at 93.5 % once).
8. **Metals lane prepared, never run** ✔ (preregistered/2026-11-02_metals_*.md, no results). The reviewer's quick look is weak (gold's
   overnight drift sits in the first 30 min after the reopen, likely a quote artefact). Note: **the founder's "NQ only" rule** — run only on request.

## Closed by the reviewers' quick checks (do not re-open)
NQ–ES two-leg spread (gross $6 vs $45 cost); overnight mean reversion (+0.03-0.06 pt gross); conditional/vol-managed overnight drift
(best t 1.95, 2025-26 negative); quarter-hour reversion (gross < commission); oil/FX/BTC lanes.

## Suggested order (each read-only research work unless marked)
1. Patch the DLL line in all Python sims and re-issue the account tables with a zero-edge control and confidence intervals.
2. One shared cost + fill module and a validation harness for one-off programs (planted edge, noise, look-ahead shift test).
3. Data repairs: September 2015 file, mask 2026-03-04/05 buy volume, volume-rolled series (needs a small data purchase).
4. Readiness standard v3 proposal (book-level R11, decay test, holdout leak fix, R6 as WARN) — founder approval.
5. Price the Databento trades history 2010-2023 for NQ + ES (founder approval to buy).
6. Then the research items 2, 5, 6, 7 above.

## Databento trades history — price estimate (2026-11-03, public pricing page only; no account or key used)
- Billing: pay-as-you-go per GB of UNCOMPRESSED binary; the per-GB price per schema is not on the public page — the exact quote comes from
  the Batch download page or `metadata.get_cost` with the founder's own key.
- Size estimate for the `trades` schema, one continuous symbol: NQ ≈ 6-9 M trade records a month (8.6 M/month measured 2024-26, fewer in
  2010-15) × ~48 bytes ≈ 0.3-0.4 GB a month → **≈ 45-60 GB for NQ 2010-07 → 2023-02**; ES trades more often, ≈ 1.5-2×.
- At the ~$0.5-2/GB third-party quotes seen for CME L1, NQ + ES ≈ **$70-350** one-off; the $125 new-account credit may cover NQ alone.
  Plans: Standard $199/mo includes only 12 months of L1 history; Plus $1,750/mo includes 16 years of L1 — not worth it for a one-off.
- Next step (founder): in the Databento portal, price GLBX.MDP3 `trades` for NQ.c.0 and ES.c.0, 2010-06-06 → 2023-03-01, and the one
  missing NQ ohlcv-1m month 2015-09. Nothing was bought.
