# 2026-11-03 — Lighter counterparty toxicity and liquidation flow (founder "do all … anything that would improve our strategy on multiple exchanges")
Written BEFORE any per-account or liquidation number was computed. Research only: in-sample archive, holdout sealed, no orders,
no mm_lab registry entry (this is a market-wide study of ALL makers' fills, not a judge run of our setting).

## Why
Our Lighter market maker loses to adverse selection (mm_lab frozen setting −1.94 bps/fill net; 10 s markout ≈ −1 bps). Lighter's
trade feed names both accounts of every fill (`ask_account_id`, `bid_account_id`, `is_maker_ask`) and lists forced liquidations
separately (`liquidation_trades[]`). No test has used either. Two questions:
A) is adverse selection concentrated in a few TAKER accounts, and do yesterday's toxic accounts stay toxic (a causal pull signal)?
B) after a liquidation burst does price continue (forced flow) or revert, and would widening/skewing have saved maker losses?

## Data (fixed)
- Venue lighter, archive `/media/theone/381C48C51C48803C/rithmic_dex/lighter/<COIN>/<DAY>.jsonl.zst`.
- Days: 2026-10-26, 27, 28, 29 only (epoch-3 in-sample, `data/mm_lab/holdout_boundaries.json` boundary 2026-10-30T00:00Z). 25 Oct
  excluded (corrupt, `data/mm_lab/excluded_days.json`). The tool refuses any file dated ≥ the frozen boundary and drops any event
  with receive time ≥ it. Holdout days are never opened.
- Coins. PRIMARY (the requested list ∩ coins recorded in-sample): AVAX OP CRV BNB ETHFI AAVE DOT XLM UNI ONDO.
  ZRO TIA ENA HBAR SUI DOGE BTC ETH SOL have NO in-sample day (their archives start 30 Oct = holdout) and cannot be used.
  SECONDARY (reported, not used for the verdict): all 24 coins recorded on all four in-sample days
  (primary + 2Z APEX ASTER AZTEC BERA CC EIGEN FIL GMX POL PYTH SEI TRUMP WIF).
- Time axis: archive receive time `r` (µs → ms) for every event. Book rebuilt with `lighter::Book` (lighter_feed.hpp); mid =
  (best bid + best ask)/2 recorded at each valid book message. mid(t) = the last mid with r ≤ t.
- Trades: only `update/trade` messages. A liquidation appears in BOTH `trades[]` and `liquidation_trades[]` with the same
  `trade_id` — every trade is counted once (dedupe by trade_id per coin-day); liquidation = present in `liquidation_trades[]` or
  type "liquidation". Types other than trade/liquidation are skipped.
- Taker = the side that is not the maker: `is_maker_ask` true → maker = ask account, taker = bid account (taker bought).
  Maker side s = +1 if the maker bought (maker was the bid), −1 if it sold.
- Maker markout at h ∈ {1, 10, 60} s: m_h = s · (mid(t+h) − P) / P · 1e4 bps, P = trade price, t = trade receive time. It
  includes the half-spread captured (same definition as mm_toxicity). Gross of fees. A trade whose t+h is past the last event of
  its day file has no m_h (no markout borrowed from the next file). Maker $ PnL_h = usd_amount · m_h / 1e4.
  Toxicity$ of a taker = −Σ PnL_10 over its trades.

## A — counterparty toxicity
A1 (descriptive) per coin and pooled: number of taker accounts, trades, $ volume, $-weighted m_1/m_10/m_60 of all fills.
A2 concentration (descriptive, all 4 days): taker accounts sorted by toxicity$; share of Σ(positive toxicity$) held by the top
   1 / 10 / 50 accounts, per coin and pooled (accounts summed over coins), also their share of trades and $ volume.
A3 PERSISTENCE (verdict). Walk-forward folds: train 26 → test 27; train 26–27 → test 28; train 26–28 → test 29.
   Per coin: eligible = takers with ≥ 10 train trades in that coin; list = top N eligible by train toxicity$ (N = 50 PRIMARY,
   N = 10 secondary). Statistic on the test day: S = Σ toxicity$ of the listed takers' test-day trades in that coin; summed
   over the primary coins → S_day; summed over folds → S_pool. Also the listed takers' $-weighted m_10 vs everyone else's.
   Controls (same aggregation, seeds shared across coins):
   (c1) random list: N accounts drawn from the same eligible set, 200 seeds;
   (c2) shuffled account labels: the test day's taker ids permuted across its trades (each account keeps its trade count, the
        list is unchanged), 200 seeds. This is the "shuffled labels" control; a day-label shuffle is NOT used because with 4
        days it mixes test-day trades into training and inflates persistence instead of nulling it.
   PASS A3 = S_pool > the 97.5th percentile of BOTH controls' S_pool, AND S_day beats both controls' 97.5th pct on ≥ 2 of 3
   folds, AND the listed takers' pooled $-weighted m_10 ≤ the rest's − 1.0 bps. Anything else = FAIL.
A4 PULL SIGNAL (verdict, only meaningful if A3 passes, computed either way). Causal flag for a test-day trade at t in coin c:
   a takers-list member (A3's per-coin N = 50 list, built from train days only) traded in coin c with receive time in
   [t − W, t − L], L = 445 ms (Lighter cancel latency, mm_lab Venue), W = 2,000 ms PRIMARY (10,000 ms secondary).
   Pulling = removing every flagged trade's maker fill. Saved$ = −Σ PnL_10 of flagged trades; pull rate = flagged $ / all $.
   Controls: (c1) random lists as in A3, 200 seeds, same flag rule; (c3) random pull — the same number of test trades drawn at
   random, 200 seeds.
   PASS A4 = pooled Saved$ > the 97.5th pct of c1 AND of c3, AND flagged $-weighted m_10 ≤ unflagged − 1.0 bps, AND Saved$ > 0 on
   ≥ 2 of 3 folds. Also reported (descriptive): pooled list variant (one cross-coin list, flag on any coin), and m_10 by decile of
   "share of the last 10 s taker $ (≤ t − L) that came from listed accounts".
A5 CROSS-MARKET (descriptive): per coin top-50 toxicity$ lists over all 4 days; number of accounts in ≥ 3 coins' lists vs the same
   count for random per-coin lists drawn from each coin's eligible set (200 seeds); "cross-market toxic bots exist" if above the
   97.5th pct.

## B — liquidations
B1 (descriptive) per coin: liquidation trades/day, $/day, share of all $ volume, size distribution.
B2 CONTINUATION (verdict). Burst = liquidation trades in one coin with gaps ≤ 2,000 ms; t0 = first print's receive time; direction
   d = sign(Σ taker-side · usd) (+1 = the liquidation BOUGHT, i.e. shorts were closed); size = Σ usd. Bursts with size ≥ $500
   PRIMARY (all bursts reported). Decision time td = t0 + 445 ms. Signed move M_h = d · (mid(td + h) − mid(td)) / mid(td) · 1e4,
   h ∈ {1, 5, 10, 30, 60, 300} s; also the impact d·(mid(td) − mid(t0 − 1 ms)).
   Controls: (bc1) size-matched ordinary taker trades: for each burst one non-liquidation trade in the same coin-day with usd in
   [0.5×, 2×] the burst size (or the closest one), signed by its taker side, same measurement, 50 seeds (mean over seeds per
   burst); (bc2) random times in the same coin-day with random sign, 200 seeds → null spread.
   Verdict per h ∈ {10, 60} (primary): CONTINUE if mean M_h > 0 with t ≥ 3 (bursts as units) AND mean(M_h − matched control) ≥
   1 bps with t ≥ 2 AND mean M_h > 0 on ≥ 3 of 4 days. REVERT = the mirror (≤ 0, t ≤ −3, ≤ −1 bps vs control, 3 of 4 days).
   Else FAIL (no tradeable effect).
B3 MAKER LOSS AROUND BURSTS (verdict). Maker fills in (td, td + W], W = 10 s PRIMARY / 60 s, split into run-over side (maker side
   s = −d) and with-flow side (s = d). Saved$ by not quoting the run-over side = −Σ PnL_10 of its fills; lost$ = Σ PnL_10 of the
   with-flow fills (a skew loses nothing there; a full widen loses both). Baseline = all fills' $-weighted m_10 that day.
   PASS B3 = run-over side $-weighted m_10 ≤ baseline − 2 bps with t ≥ 3 (per-burst $-weighted means as units) AND Saved$ > 0 on
   ≥ 3 of 4 days.

## Limits stated now
- These are ALL makers' fills (Lighter's LLP and other makers included), not our own. Our resting $14 quotes are a subset (top of
  book, small); a market-wide effect is necessary, not sufficient, for an mm_lab gain. Only an mm_lab run of a spec'd feature
  settles that.
- Removing fills one at a time ignores queue/inventory/rate-limit knock-ons (same caveat as mm_toxicity).
- 4 days is a short history for persistence; a PASS here means "worth a feature in mm_lab", not "trade it".
- Account ids are opaque numbers; no identification of owners is attempted or reported beyond the ids.

## If something passes
Write the exact mm_lab feature spec (name, window, causality rule, list-building rule) into the report so it can be added after the
concurrent mm_lab.hpp edit lands. Do not edit mm_lab.hpp / hl_mm.hpp here.
