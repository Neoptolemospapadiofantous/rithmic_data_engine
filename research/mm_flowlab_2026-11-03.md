# mm_flowlab — Lighter counterparty toxicity and liquidation flow (2026-11-03)

Pre-registration: `research/preregistered/2026-11-03_mm_counterparty_liquidations.md` (written before any number below).
Tool: `src/dex/mm_flowlab_main.cpp` (CMake target `mm_flowlab`, built in `build-flow/`), run
`build-flow/mm_flowlab --threads 3 --out data/mm_flowlab/run_2026-11-03.md` (1.5 min, ~60 MB RSS). Full output:
`data/mm_flowlab/run_2026-11-03.md` (pre-registered part alone: `run_2026-11-03_prereg_only.md`).
Data: Lighter archive, in-sample 26–29 Oct 2026 only (epoch-3 boundary 2026-10-30T00:00Z — the tool refuses any later day and
drops any later event; 25 Oct excluded). Research only.

## Verdicts

| question | verdict | key number |
|---|---|---|
| A3 persistence, per-coin top-50 lists (PRIMARY) | **FAIL** | pooled toxicity$ −7,414 vs random-list p97.5 +73; 1/3 folds beat both controls |
| A3 persistence, per-coin top-10 lists (secondary, pre-registered) | **PASS** | listed takers' maker m10 −1.11 bps vs everyone else +3.96 bps; $1,020 vs random p97.5 $353; 3/3 folds |
| A4 causal pull "a listed taker traded in [t−2 s, t−445 ms]" (N=50, PRIMARY) | **FAIL** | pulling LOSES $11,052 (flagged fills m10 +5.07 vs unflagged +2.43 bps) |
| A4 same rule at N=10 (EXPLORATORY, post-hoc) | FAIL (not a verdict) | pulling loses $10,224; flagged fills +10.1 bps vs +2.1 |
| A5 same toxic takers across coins | no more than chance | 37 accounts in ≥3 coins' lists vs random p97.5 37 |
| B2 continuation after liquidation bursts ≥ $500 | **FAIL** (n = 26 bursts) | 10 s −3.4 bps t −0.3; 60 s −27 bps t −1.7 (leans REVERT, not significant) |
| B3 widen/skew after bursts | **FAIL** | run-over-side maker fills earned **+42.7 bps** m10; not quoting them would have cost $3,102 |

**Bottom line: nothing here is an mm_lab feature.** Counterparty identity is real and persistent (a handful of takers per coin are
toxic day after day), but it is only known AFTER the fill, and its causal proxy (the toxic taker was just active) marks the
market's *best* fills, not its worst. Liquidations on these coins are rare (26 bursts ≥ $500 in 4 days, 10 coins) and the
market after them does not continue.

## Setup (as pre-registered)
- Maker markout m_h = maker side · (mid(t+h) − fill price) / price · 1e4, h = 1/10/60 s, receive-time axis, mid from the rebuilt
  book (`lighter::Book`). Includes the half-spread; gross of fees. Toxicity$ of a taker = −Σ usd · m10.
- Every fill is counted once by `trade_id`: **every liquidation appears in both `trades[]` and `liquidation_trades[]`** (166 of 166
  in these 4 days) — see "side finding" below.
- Coins: ZRO TIA ENA HBAR SUI DOGE BTC ETH SOL have **no in-sample day** (their archives start 30 Oct, i.e. holdout), so PRIMARY =
  AVAX OP CRV BNB ETHFI AAVE DOT XLM UNI ONDO; SECONDARY = all 24 coins recorded 26–29 Oct.

## A — counterparty toxicity

### A1/A2: the market as a whole, and concentration (primary, 4 days)
Market-wide, makers EARN: pooled $-weighted m10 = **+3.10 bps** (m1 +1.91, m60 +2.82) on $75 M / 149,730 fills, 3,886 taker and
1,190 maker accounts. That is the opposite of our own fills (≈ −1 bps at 10 s, mm_lab −1.94 net): our small top-of-book quotes are
a toxic subset of the market's fills, not a sample of it. Only CRV (−0.83) and DOT (−2.31) are maker-negative at 10 s.

Concentration of the positive toxicity$ (taker accounts that net-hurt makers):

| set | top 1 | top 10 | top 50 | top-10's share of $ volume |
|---|---|---|---|---|
| pooled 10 coins | 19 % | 66 % | 92 % | 16 % |
| per coin (range) | 11–37 % | 69–98 % | 97–100 % | 11–54 % |

Adverse selection is concentrated in very few accounts: the top 10 takers per coin carry 69–98 % of all maker losses while doing a
minority of the volume. Per-coin table: `data/mm_flowlab/run_2026-11-03.md`.

### A3: does yesterday's toxic list stay toxic? (walk-forward 26→27, 26–27→28, 26–28→29)

| list | test day | listed toxicity $ | random list p97.5 | shuffled labels p97.5 | beats both |
|---|---|---|---|---|---|
| N=50 | 27 Oct | −169 | −166 | −596 | no |
| N=50 | 28 Oct | −60 | −215 | −659 | yes |
| N=50 | 29 Oct | −7,186 | +889 | −3,538 | no |
| N=10 | 27 Oct | +155 | +18 | −146 | yes |
| N=10 | 28 Oct | +140 | +79 | −221 | yes |
| N=10 | 29 Oct | +725 | +515 | −1,662 | yes |

- **N=50 (primary) FAIL.** Most coins have far fewer than 50 net-toxic takers, so a top-50 list is mostly *benign* accounts
  (listed m10 +3.56 vs rest +3.15). The pre-registered primary was a poor size choice — recorded, not re-chosen.
- **N=10 (secondary) PASS** on every item: pooled $1,020 vs random-list p97.5 $353 and shuffled-label p97.5 −$2,423; 3/3 folds;
  the listed takers' fills m10 **−1.11 bps** vs the rest **+3.96** (Δ −5.1 bps, pre-registered bar −1.0). Secondary 24-coin run
  (exploratory) agrees: −2.05 vs +2.92 bps.
  So: *who* takes you is persistent information. 4 days is short; this is a "real effect", not a trading rule.

### A4: can we act on it before the fill?
We never see the taker before the fill. The only causal proxy is "a listed taker traded in this coin in [t − W, t − 445 ms]"
(445 ms = Lighter cancel latency).

| rule | saved by pulling | pull rate ($) | flagged m10 | unflagged m10 | random-list p97.5 | random-pull p97.5 |
|---|---|---|---|---|---|---|
| N=50, W 2 s (PRIMARY) | **−$11,052** | 32 % | +5.07 | +2.43 | −$3,193 | −$2,217 |
| N=50, W 10 s | −$15,943 | 62 % | +3.77 | +2.47 | −$12,112 | — |
| N=10, W 2 s (exploratory) | −$10,224 | 15 % | **+10.14** | +2.08 | +$2,628 | −$733 |
| cross-coin top-50 list, W 2 s (descr.) | −$14,268 | 49 % | +4.25 | +2.33 | — | — |

The flag marks the market's **best** fills: right after a toxic taker hits, the following fills pay makers ~+10 bps at 10 s, i.e.
the price snaps back after those takers' moves (they are toxic at the fill, the market reverts behind them). Share-of-recent-volume
bins tell the same story: fills with > 25 % of the last 10 s taker $ from listed accounts have m10 +5.3 … +7.7 bps vs +0.8 … +3.8
below that. **FAIL — and the sign says "quote, don't pull", after a toxic burst.** That reversion is NOT tested here as a rule
(no pre-registration; 29 Oct, BNB's big day, dominates the $) — see "next" below.

### A5: cross-market bots
Per-coin top-50 lists over all 4 days: 37 accounts sit in ≥ 3 coins' lists vs 32 (median) / 37 (p97.5) for random lists drawn from
each coin's active takers — **no more overlap than chance** (24-coin run: 63 vs p97.5 64). A few ids (281474976499586,
281474976483193, 281474976483190, 366058) appear in nearly every coin's list, but so do the busiest takers in random lists: they are
everywhere because they trade everywhere.

## B — liquidations

### B1: frequency and size (primary, per day)
Rare and small: BNB 11.8 liquidation fills/day ($50.9k/day, max single $98k), UNI 6.5, AAVE 5.5, ONDO 3.8, OP 3.0, AVAX 2.5
($4.3k/day), CRV none; 0.1–0.5 % of $ volume. Bursts (gaps ≤ 2 s): 110 in 4 days, **26 ≥ $500**; 14 extra coins add none ≥ $500.

### B2: does price continue after a burst? (decision time = first print + 445 ms; + = in the liquidation's direction)

| h | mean M bps | t | size-matched control | M − control (t) | days > 0 | verdict |
|---|---|---|---|---|---|---|
| 1 s | −1.16 | −0.45 | +0.19 | −1.35 (−0.52) | 1/4 | — |
| 10 s | −3.42 | −0.32 | −0.14 | −3.28 (−0.31) | 1/4 | **FAIL** |
| 60 s | −27.35 | −1.68 | −0.45 | −26.90 (−1.66) | 0/4 | **FAIL** |
| 300 s | −15.95 | −0.66 | +7.66 | −23.6 (−0.94) | 0/4 | — |

Impact up to the decision time +1.24 bps (t 1.2). After that the mid leans back AGAINST the liquidation (REVERT side) at every
horizon, 0/4 days positive at ≥ 30 s, but n = 26 and t ≥ −1.7: not significant either way. "Go with the money" does not apply to
Lighter liquidations at this size — they are small, and the book absorbs them.

### B3: would widening / skewing after a burst have saved maker losses?
Maker fills on the run-over side within 10 s of a burst earned **+42.7 bps** at 10 s (259 fills, $0.73M; with-flow side +41.0);
per burst vs the day's baseline +12.3 bps (t 1.2). Not quoting the run-over side would have **lost $3,102** (all on 29 Oct; W 60 s:
−$5,087). **FAIL** — after a liquidation the maker should, if anything, keep quoting.

## Side finding (not changed here)
`src/dex/lighter_feed.hpp` `parse_trades()` reads both `trades[]` and `liquidation_trades[]`, and Lighter puts every liquidation in
both (166/166 verified) — so every liquidation fill is replayed TWICE in mm_lab / mm_sim / mm_paper (the trade-through volume that
fills our simulated quotes is doubled on those prints). Liquidations are 0.1–0.5 % of $ volume, so the effect on past results is
small, but the fix is one line (skip `liquidation_trades[]`, or dedupe by `trade_id`). Owner of lighter_feed.hpp / mm_lab to decide
— it is used by the live paper engines too.

## mm_lab feature spec
**None** — nothing passed in a form that is causal and helps. For the record, the one effect that is real (A3 N=10) would need:
`taker_toxic_recent@W` = 1 if a member of the coin's top-10 toxicity$ takers (list built from completed UTC days strictly before the
replay day, ≥ 10 fills, toxicity$ = −Σ usd·m10 of all makers' fills) printed a fill in [t − W, t − cancel_ms]. On this data that flag
would make mm_lab *quote more*, not pull (flagged fills +10 bps).

## Next (not run, would need its own pre-registration)
1. Our own fills: join mm_paper / live fills to the taker id of the matching Lighter trade (`tx_hash`/time/price) — the market-wide
   picture (+3 bps) is not ours (−1 bps); the question that matters is which takers hit OUR $14 quotes.
2. Post-toxic-burst reversion as a quoting rule ("after a listed taker's fill, re-quote / tighten on the side it hit"), judged in
   mm_lab with holdout — the A4 numbers are its in-sample motivation, with 29 Oct dominating.
3. Liquidations: re-test on a larger set once ≥ 4 weeks of in-sample exist; 26 bursts cannot decide anything.

## Limits
All makers' fills, not ours; fills removed one at a time (no queue / inventory knock-on); 4 days; 29 Oct (BNB 23k fills, most of the
liquidations) dominates the $ totals. The exploratory rows were added after the pre-registered results were read and cannot pass.
Random-control seeds in the exploratory section differ from the pre-registered N=10 run (the pull controls draw from the same RNG),
so its control percentiles differ slightly ($706 vs $353 pooled p97.5); the pre-registered numbers are the ones above.
