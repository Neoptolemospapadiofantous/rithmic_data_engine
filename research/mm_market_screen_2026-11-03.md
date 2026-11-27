# Market-making market screen — where does it work? (2026-11-03, in-sample only)

Pre-registration: `research/preregistered/2026-11-03_mm_market_screen.md` (written before any run).
Question (founder: "anything that would improve our strategy of doing this on multiple exchanges on multiple finance
instruments"): which **venue × instrument class × market** makes money for our market maker, and which market
features predict that. This screen does not tune one setting on one venue.

**Answer: no screening rule holds, and no instrument class is positive on more than one venue. The data we hold
in-sample cannot answer the instrument-class question at all**: every Lighter stock, FX, commodity and index perp
(and BTC/ETH/SOL) began recording on 30 Oct or later, which is inside Lighter's sealed holdout. The one actionable
finding is about **request budget, not markets**: on Lighter, the same 10 coins earn +$7 at +1.3 bps with one
account per market, against −$11 at −1.9 bps when one account quotes all ten.

## Method
- Judge: `build-exp/mm_lab run` (read-only binary): NoCross fills, pessimistic queue, venue fees and latency, Lighter
  limited to 60 requests/min per account. Runs went to a scratch registry (`data/mm_lab/runs/screen1103_*/registry.jsonl`),
  so the screen did not spend the pinned registry's α. The prereg carries the screen's own count instead.
- Two variants, $14 a quote: **frozen** (the venue's frozen setting) and **w8** (`half_width_ticks` 8).
- Lighter: each market is its own idea, i.e. its own account. Other venues: `markets: all`, no rate limit modelled,
  so markets are independent.
- 10-s markouts per coin-day come from `mm_lab daily` (frozen, $14) → `data/mm_lab/runs/screen1103_daily/`.
- Market features come from a scratch reader over the same in-sample events. Medians per coin-day: time-weighted
  spread (bps and strategy ticks), tick size in bps, trades per minute, $ traded per day, 1-min volatility, top-of-book $.
- In-sample windows: Lighter 26–29 Oct (4 days, 24 markets). Extended, Aster and Paradex 26 Oct 00:00–23:00 (one day).
  hyperliquid_hist: 12 month-first days, 2024-11 → 2025-10, 27 markets, 1.5 bps maker fee. 25 Oct is excluded
  (damaged archive). No holdout was opened.

## What instruments exist vs what can be tested
Lighter lists 213 active markets. Classified from metadata only: 90 alts, 62 single stocks (incl. pre-IPO ANTHROPIC,
OPENAI, SPCX), 15 majors, 15 memes, 11 commodities (XAU, XAG, WTI, BRENTOIL, NATGAS, PAXG, …), 11 index/rates
(SPY, QQQ, IWM, US500, US10Y, …) and 9 FX pairs. All have 0/0 fees.
**In-sample, only 24 of them have data**: 21 alts, 3 majors (BNB, AVAX, DOT) and 2 memes (TRUMP, WIF). The other venues
and Tardis hold only crypto. So **stock perps, FX and commodities cannot be screened without opening holdout days.**
That is the founder's call (see "Next").

## Venue × class (frozen | w8, $14 a quote; P&L in $, net in bps of traded volume)

| venue | class | markets (+) | frozen P&L | frozen net bps | w8 P&L | w8 net bps |
|---|---|---|---|---|---|---|
| lighter (1 acct/market, 4 d) | major | 3 (2) | +3.37 | +0.93 | +4.36 | +2.81 |
| | alt | 19 (9) | −7.10 | −1.41 | −0.75 | −0.20 |
| | meme | 2 (2) | +6.09 | +16.3 | +5.11 | +30.0 |
| | **all** | 24 (13) | **+2.35** | **+0.26** | **+8.72** | **+1.58** |
| extended (23 h) | major | 6 (3) | +0.00 | +0.15 | +0.01 | +0.89 |
| | alt | 18 (10) | +1.83 | +6.12 | +0.68 | +4.01 |
| | meme | 1 (1) | +0.36 | +28.9 | −0.33 | −79.1 |
| | **all** | 25 (14) | **+2.20** | **+6.43** (260 fills) | **+0.36** | **+1.91** |
| aster (23 h) | major | 6 (2) | −0.48 | −1.79 | +0.01 | +0.09 |
| | alt | 25 (6) | −2.46 | −1.09 | −0.73 | −1.04 |
| | meme | 3 (1) | −1.47 | −112 | −0.03 | −15.2 |
| | **all** | 34 (9) | **−4.41** | **−1.73** | **−0.74** | **−0.88** |
| paradex (23 h) | all | 11 (0) | −63.13 | −946 | −63.06 | −1,107 |
| hyperliquid_hist (12 d) | major | 3 (1) | +0.10 | +0.01 | +1.73 | +0.60 |
| | alt | 20 (12) | +11.57 | +0.21 | +3.09 | +0.10 |
| | meme | 4 (1) | −4.87 | −1.83 | −3.27 | −1.99 |
| | **all** | 27 (14) | **+6.80** | **+0.10** (47,799 fills) | **+1.55** | **+0.05** |

Class cells against the prereg bar (t over markets ≥ 3.0): **none passes**. The best is Lighter w8 majors at t = 1.16.
The amounts are tiny: the biggest venue total is +$8.72 over 4 days and 24 markets.
- **Memes**: positive on Lighter (2 markets, the luckiest cell) and negative on Aster and on 12 months of Hyperliquid
  (−1.8 bps, 1 of 4 markets positive). Not a class to favour.
- **Majors** sit near zero everywhere: deep books, spreads of 1–2 ticks, and the queue is long.
- **Alts** are positive on Extended and Hyperliquid, and negative on Lighter (frozen) and Aster.
- **Paradex is a data problem, not a market result.** Its archived book is a shell: median spread 500–5,500 bps,
  ~0 trades/min. All 11 markets lose, and one alt lost $56 on a phantom book. Do not judge Paradex on this archive.
- **w8 vs frozen** wins on Lighter (+1.58 vs +0.26 bps), Aster (−0.88 vs −1.73) and on Lighter majors and alts, but
  loses on Extended and Hyperliquid. That partly confirms the RL "width 8 > 5" result: on Lighter yes, elsewhere no.

## Markets — top and bottom (frozen $14 unless noted)
Market-level bar: t ≥ 3.6 (Bonferroni over ~322 market tests). **0 of 56 cards pass. The best t is 2.17** (Lighter ONDO
w8, 77 fills, +$5.33).
- Top: Lighter TRUMP +$4.02 (+23 bps, 140 fills), ONDO +$3.79, DOT +$3.31, SEI +$2.45, XLM +$2.26; Hyperliquid ME
  +$13.33 (3,129 fills, +3.1 bps), FIL +$9.21, AAVE +$5.94; Aster ZRO +$2.20; Extended ZRO +$1.56 (10 fills).
- Bottom: Lighter FIL −$5.11, OP −$4.52, CC −$2.81 (1,239 fills), APEX −$2.48, 2Z −$1.42 (APEX and 2Z have ~$0–2k/day
  traded and >100 bps spreads); Hyperliquid POL −$9.04, ONDO −$5.64, XLM −$4.01; Aster ARB −$1.92.
- **The same coin does not keep its sign across venues.** ONDO: Lighter +21.9 bps, Extended +78, Aster −44,
  Hyperliquid −2.2. TRUMP: Lighter +23, Aster −249, Hyperliquid +1.0. FIL: Lighter −11.7, Extended −51,
  Hyperliquid +1.3. So the coin itself is not what makes a market work.

## Which features predict a positive market? (Spearman of market P&L with each feature; frozen | w8)

| feature | lighter | extended | aster | hyperliquid_hist |
|---|---|---|---|---|
| spread in ticks | −0.27 / −0.30 | −0.16 / −0.05 | +0.17 / −0.11 | +0.22 / +0.08 |
| spread bps | −0.18 / −0.18 | +0.29 / +0.22 | +0.13 / −0.08 | +0.26 / +0.00 |
| trades / min | −0.01 / +0.03 | +0.03 / +0.02 | −0.14 / +0.12 | −0.33 / −0.11 |
| $ traded / day | +0.13 / +0.20 | −0.16 / −0.29 | −0.22 / −0.08 | −0.36 / −0.16 |
| 1-min volatility | −0.22 / −0.03 | +0.26 / +0.18 | +0.24 / +0.30 | −0.25 / −0.24 |
| tick bps | +0.09 / +0.24 | +0.30 / +0.21 | +0.02 / −0.01 | −0.02 / −0.16 |
| top-of-book $ | +0.13 / −0.05 | −0.24 / +0.05 | −0.32 / −0.24 | −0.14 / +0.02 |

No feature has the same sign on all four venues for either variant, and none is above |0.4|.

**Screening rules.** Each was chosen on Lighter and applied unchanged elsewhere. The prereg bar: net > 0 on Lighter
and on ≥ 3 of the other 4 venues, and better than the unselected markets on each.

| rule (chosen on Lighter) | lighter sel / rest bps | extended | aster | hyperliquid_hist | holds? |
|---|---|---|---|---|---|
| frozen: spread < 53 ticks AND tick < 0.60 bps (best pair, 2-feature grid) | +3.37 / −4.92 | +6.1 / rest +11.2 | −1.1 / rest −8.4 | +0.20 / rest −0.27 | **no** (Aster < 0; Extended rest better) |
| w8: spread < 53 ticks AND tick ≥ 0.14 bps | +11.8 / −3.4 | +7.8 / −73 | −3.5 / rest +5.8 | +0.12 / −0.21 | **no** |
| frozen: spread ≥ 9.3 ticks AND ≥ $165k/day (the "spread ≥ X, volume ≥ Y" shape) | +1.83 / −4.5 | −2.6 / rest +19 | −2.8 / rest +2.6 | +0.28 / −0.46 | **no** |
| w8: spread ≥ 9.3 ticks AND ≥ $21k/day | +2.64 / −22 | −2.0 / rest +10.5 | −3.0 / rest +10.3 | +0.26 / −2.6 | **no** |

Every rule that separates Lighter markets cleanly flips sign on Extended or Aster. **Screening rule: none holds.**
The one clear exclusion is trivial: markets with almost no trading (Lighter 2Z, APEX: ≤ $2k/day, spread > 100 bps)
lose on every variant.

**Robustness on Hyperliquid's long history** (frozen, $14, per day): +$6.80 in total but **positive on only 4 of 12
month-first days**. Per class: alts 6/12, majors 6/12, memes 6/12. Nothing to confirm.

## The one thing that moved P&L: request budget on Lighter
Same 10 coins (AVAX OP CRV BNB ETHFI AAVE DOT XLM UNI ONDO), same window 26–29 Oct, same $14, same judge:

| | one account quotes all 10 (`cb1103`) | one account per market (this screen) |
|---|---|---|
| frozen | −$10.66, −1.94 bps (4,254 fills) | **+$7.05, +1.27 bps** (4,307 fills) |
| w8 | +$1.24, +0.40 bps (2,392 fills) | **+$13.28, +4.69 bps** (2,169 fills) |

That is a gap of ~3–4 bps from request capacity alone. Lighter's 60 requests/min per account is the binding
constraint when one account quotes many markets: quotes go stale while the account waits its turn. This is
in-sample, one 4-day window, not a PASS. But it is the most consistent lever in this screen, and mm_lab can judge it
properly: `"rate_limit": {"accounts": N}` (1–10) on one idea over many coins.

## Verdict
- **Instrument class**: not answerable in-sample for stocks, FX, commodities, indices or BTC/ETH (no data before
  Lighter's holdout boundary). Within crypto: no class is positive on more than one venue at the prereg bar.
- **Venue**: Hyperliquid-hist and Lighter (per-market accounts) are ≈ 0 to slightly positive. Extended is +6.4 bps on
  only 260 fills in 23 h. Aster is negative. Paradex cannot be judged (shell archive).
- **Screening rule: none holds** (4 rules tested, all flip on Extended or Aster).
- **Markets**: 0 of 56 pass. Best t 2.17 vs 3.6 needed.

## Next (founder's call — nothing here opens a holdout)
1. Judge "one account per N markets" on Lighter as a pre-registered mm_lab idea (`rate_limit.accounts` 2/5/10, frozen
   and w8). It is cheap, and it is the only effect bigger than the noise here.
2. To screen stock, FX and commodity perps, those markets need an in-sample window of their own. One option: pre-register
   a per-market split for markets first recorded after 30 Oct (first 70 % of each market's own days in-sample). That
   moves the judge's epoch, so it is the founder's decision. The 8 AI/chip-stock paper engine (`mm-paper-ai8-local`)
   then gives the forward check.
3. Extended's +6.4 bps is the best venue figure, but it rests on 260 fills in 23 hours. It needs more recorded days
   before it means anything. Its sealed holdout (from 26 Oct 23:00) is the confirmation.
4. Paradex: fix the archive (the API book is a shell) before any further Paradex result is quoted.

Files: runs `data/mm_lab/runs/screen1103_{lighter_0,lighter_1,lighter_2,extended,aster,paradex,hyperliquid_hist,daily}/`.
