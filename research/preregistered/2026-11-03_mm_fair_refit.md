# 2026-11-03 — fair-price refit for the Lighter market maker (founder "start all three", idea 3)
Written BEFORE any multi-day fit was run. Research only: in-sample archive, no holdout, no orders.

## Question
mm_fairlab's only run (data/mm_fairlab/2026-10-26_d135.md) fitted on ONE day (26 Oct, first half → second half): all-features
ridge 10 s R² ≈ 1.5 %, bn_gap best single (1.0 %). Today's Binance-anchor fair prices failed in mm_lab (fp1103: net −1.36 bps vs
the same-size base −1.94). Does a fair price fitted on more days keep a positive OUT-OF-SAMPLE R² on later days, and if so,
does quoting around it (fair = mid × (1 + Σ βᵢ xᵢ / 1e4)) beat the frozen setting on honest-fill P&L?

## Data (fixed)
- Venue lighter. Coins: the fp1103 list (AVAX OP CRV BNB ZRO ETHFI AAVE TIA ENA DOT HBAR XLM UNI SUI DOGE ONDO); those without a
  Lighter archive in the window drop out by themselves (expected: AVAX OP CRV BNB ETHFI AAVE DOT XLM UNI ONDO).
- Days: 2026-10-26, 27, 28, 29 — the in-sample period of mm_lab's frozen epoch-3 split (holdout from 30 Oct 00:00 UTC; the tool
  refuses any day at or after the frozen boundary). 25 Oct is excluded (damaged archive; also no Binance reference that day).
- Features = mm_lab's OWN causal frame (compute_frame in src/dex/mm_lab.hpp, same loaders, Binance history + 135 ms where present,
  else the live archive by receive time), so a fitted coefficient means exactly what mm_lab will compute:
  bn_basis_bps, hl_basis_bps, ext_basis_bps, bn_lead_bps@500, bn_lead_bps@1000, cross_venue_lead_bps@500,
  cross_venue_lead_bps@1000, ext_lead_bps@500, ext_lead_bps@1000, book_imbalance, book_imbalance5,
  trade_flow_imbalance@1000, trade_flow_imbalance@5000, mid_move_bps@1000. An unavailable value (warm-up, stale or missing
  reference) counts as 0 — the same rule the linear fair will use in mm_lab (the term drops out).
- Samples: a 250 ms grid per coin-day; at grid time g the frame value of the last Lighter event with t ≤ g. Target y_h = Lighter
  mid at g + h minus mid at g, bps, h = 1 s and 10 s (10 s is primary: mm_lab's mk10). A sample is dropped when the last Lighter
  book is older than 5 s at g or the target runs past the day.

## Models (fixed)
Ridge with intercept, penalty λ = 0.01 on standardised coefficients (as mm_fairlab), fitted from sufficient statistics.
- pool_all: one coefficient set for all coins, all 14 features.
- pool_basis: bn_basis_bps + hl_basis_bps + ext_basis_bps.
- pool_bn: bn_basis_bps only.
- coin_all: per-coin ridge, all features (information; mm_lab cannot use per-coin coefficients today).
- each feature alone, pooled (information).

## Splits (fixed)
Walk-forward, expanding: F1 fit 26 → score 27; F2 fit 26–27 → score 28; F3 fit 26–28 → score 29.
"More data?" check: F2' fit 27 → score 28, F3' fit 28 → score 29 (previous day only) against F2 / F3.
Score: out-of-sample R² vs "the mid does not move" = 1 − ΣSSE / Σy², pooled over coins; and per coin.

## Pass rule for step 3 (fixed)
A model is carried to mm_lab only if, at 10 s, its pooled R² > 0 on ALL three folds AND R² > 0 on ≥ 55 % of the coins on every
fold. Candidates in order pool_all, pool_basis, pool_bn; if more than one passes, the one with the highest mean fold R² is carried
(one idea only — each mm_lab idea spends alpha). If none passes: stop, no mm_lab idea.

## mm_lab idea (fixed, if a model passes)
- New fair type "linear": fair = mid × (1 + (c + Σ βᵢ xᵢ) / 1e4); unavailable xᵢ contribute 0.
- Coefficients = the carried model fitted on 26–27 Oct (= fold F2's fit), 10 s target. Intercept set to 0 (a fitted intercept is
  the window's drift, not a fair price).
- LEAKAGE, stated: no clean pre-window fit exists — 25 Oct is excluded and has no Binance reference. So the coefficients come
  from the first two of the four in-sample days mm_lab evaluates on. The honest out-of-sample part of the mm_lab card is the
  28–29 Oct day units; they are reported separately.
- Same 16 markets and size $14 as fp1103 (base same-size −1.94 bps). Neighbours: every coefficient × 0.75 and × 1.25.
- mm_lab's own pre-registered PASS rule decides. --holdout is not run.

## Result (2026-11-03, appended after the run — data/mm_fairlab/2026-11-03_walk.{md,json,log})
10 coins had Lighter data (AVAX OP CRV BNB ETHFI AAVE DOT XLM UNI ONDO). Out-of-sample 10 s R² %, pooled (coins with R² > 0):

| model | F1 26 → 27 | F2 26–27 → 28 | F3 26–28 → 29 | F2' 27 → 28 | F3' 28 → 29 |
|---|---|---|---|---|---|
| pool_all | 0.380 (8/10) | 0.251 (5/10) | 0.373 (10/10) | 0.030 (5/10) | 0.377 (10/10) |
| pool_basis | 0.266 (8/10) | 0.056 (5/10) | 0.189 (8/10) | −0.221 (3/10) | 0.150 (8/10) |
| pool_bn | 0.229 (8/10) | 0.027 (5/10) | 0.222 (8/10) | −0.261 (3/10) | 0.171 (8/10) |

**Verdict: no model passes** — pooled R² stays positive on every fold, but on F2 (score 28 Oct) only 5 of 10 coins are positive
for every candidate (rule: ≥ 55 %). Per the rule above: stop, no mm_lab idea, no alpha spent. The "linear" fair type was built and
unit-tested before the result was known; it stays in mm_lab, unused.
Other findings: R² is far below the one-day run's 1.5 % (10 s) — ~0.3 % at 10 s, ~1.3–1.7 % at 1 s; more data helped on F2 (0.251
expanding vs 0.030 previous-day-only) and made no difference on F3 (0.373 vs 0.377). The only features positive on every fold and
every coin are the Binance moves (bn_lead_bps@500/1000, 10/10 coins every fold, 0.05–0.15 % at 10 s, 0.1–0.8 % at 1 s); bn_basis
flips sign on half the coins on 28 Oct; Hyperliquid basis, book imbalance, trade flow and own mid move ≈ 0.
