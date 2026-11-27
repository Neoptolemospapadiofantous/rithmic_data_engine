# 2026-11-03 — Market-making MARKET SCREEN: where does it work (venue × instrument class × market)?
Written BEFORE any run of this screen. Founder ask: "anything that would improve our strategy of doing this on multiple
exchanges on multiple finance instruments". Instead of tuning one setting on one venue, screen every market we hold
in-sample data for and ask which venue / class / market characteristics predict a positive market.

## Data actually available in-sample (checked before writing this)
Each venue's frozen split in `data/mm_lab/holdout_boundaries.json` (25 Oct excluded everywhere — OOM-damaged archive):
- **lighter**: in-sample 2026-10-26 → 2026-10-30 00:00 UTC (4 days). Only **24 markets** were recorded then (all crypto
  alts / L1s: 2Z AAVE APEX ASTER AVAX AZTEC BERA BNB CC CRV DOT EIGEN ETHFI FIL GMX ONDO OP POL PYTH SEI TRUMP UNI WIF XLM).
  The other ~160 Lighter markets — BTC, ETH, SOL, every stock perp (NVDA, AAPL, …), FX (EURUSD, GBPUSD, AUDUSD, NZDUSD),
  commodities (BRENTOIL, NATGAS, PAXG-gold) and index perps (SPY, QQQ, IWM) — start 30 Oct or later, i.e. ENTIRELY inside
  Lighter's sealed holdout. They are NOT run here (no peeking, not even descriptive features). Classification uses only
  metadata (`rithmic_dex/lighter/_meta`, `funding/lighter_markets.txt`).
- **extended / aster / paradex**: in-sample 2026-10-26 00:00 → 23:00 UTC (≈ 23 h, one day): 32 / 37 / 23 markets.
- **hyperliquid_hist** (Tardis month-firsts): in-sample 12 days 2024-11-01 … 2025-10-01, ~45 alt markets, 1.5 bps maker fee.

## Variants (exactly two, per venue, at $14 per quote)
1. `frozen` — the venue's frozen setting (`data/mm_gates/params_<venue>.json`; built-in for hyperliquid_hist), size $14.
2. `w8` — the same with `half_width_ticks` 8 (the RL study's best single action, `data/mm_rl/results.json`).
Judge = `build-exp/mm_lab run` (NoCross fills, pessimistic queue, venue fees + latency + Lighter rate limit as pre-registered
in `src/dex/mm_lab.hpp`). Lighter is rate-limited per account: each Lighter market is its OWN idea (one account per market,
60 req/min) so a market is not judged under the load of 23 others. Other venues: one idea over `"markets":"all"` (no rate
limit modelled → coins are independent). Runs go to a SCRATCH registry (`data/mm_lab/runs/screen1103_*/registry.jsonl`)
so the screen does not spend the pinned registry's α; this file carries the screen's own multiple-testing count instead.
The mm_lab card verdicts (PASS/FAIL vs the baseline) are recorded but are NOT this screen's rule.

## Per-market metrics
fills, $ volume, P&L, net bps (P&L / volume), 10-s markout (frozen only, via `mm_lab daily`, per coin-day), per-unit
P&L (coin-days on Lighter; 4-h blocks elsewhere — only one in-sample day), and market features from the in-sample archive
(scratch tool reading the same events the judge reads): time-weighted spread in bps and in strategy ticks, tick size in
bps of price, trades per minute, $ traded per day, 1-min realised volatility (bps), top-of-book depth $.

## Instrument classes (fixed now, from metadata, before results)
majors (BTC ETH SOL XRP BNB DOGE ADA LINK AVAX LTC BCH TRX DOT HYPE SUI) · alts (everything else crypto with a project
behind it) · meme (FARTCOIN TRUMP WIF PUMP POPCAT PENGU kPEPE 1000PEPE/BONK/SHIB/FLOKI MELANIA SPX USELESS GOAT ANIME BOME
CASHCAT MEME-like) · stock perps (single equities + ETFs) · FX · commodities (incl. PAXG gold). Only the first three have
in-sample data.

## Multiple-testing count
Market level: 2 variants × (24 + 32 + 37 + 23 + ~45) ≈ **322 market tests** → Bonferroni one-sided α = 0.025/322 →
**t ≥ 3.6** on the per-unit P&L. With 4 coin-days (Lighter) or 6 four-hour blocks (others) a market-level PASS is close
to impossible by construction; that is stated, not hidden.
Class / rule level: ≤ 3 classes × 2 variants × 5 venues = 30 class cells + ≤ 10 screening rules (each a pair of
thresholds on two features) = **40 tests** → α = 0.025/40 → **t ≥ 3.0**.

## Pass rule
- **Market** (per venue × variant): net bps > 0 · ≥ 30 fills · P&L > 0 on ≥ 55 % of its units · t(units) ≥ 3.6.
- **Class cell**: pooled net bps > 0 · ≥ 55 % of its markets with P&L > 0 · t over markets ≥ 3.0 (each market one point).
- **Screening rule** ("quote only markets with feature A ≥ X and B ≥ Y"): thresholds chosen on Lighter in-sample (the
  venue with the most days), then applied UNCHANGED to extended, aster, paradex and hyperliquid_hist in-sample. It holds
  only if the selected set is net > 0 on Lighter AND on ≥ 3 of the 4 other venues, and beats the unselected set on each.
- **Robustness**: any class or rule that holds is re-checked on hyperliquid_hist (long history, 12 month-first days,
  where those markets exist) — positive on ≥ 55 % of the days.
- Anything chosen here is a CANDIDATE only. Confirming it on each venue's sealed holdout (and running the post-30-Oct
  Lighter markets: stocks, FX, commodities, BTC/ETH) is the founder's call — this screen never opens a holdout.
