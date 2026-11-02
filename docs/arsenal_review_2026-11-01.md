# Strategy arsenal review — 2026-11-01

Everything validated so far, in one place, with the numbers that decide a prop payout. Figures are edge_lab walk-forward (NQ, cost 1 pt,
MNQ $2/pt) unless noted; "2025-26" is the sealed holdout. Sources: research/README.md ledger rows of 2026-10-16 → 2026-11-01.

## A. Prop-legal day-session strategies (flat 15:55)

| strategy | rule in one line | trades/yr | win | pts/trade 2010-24 | PF | 2025-26 | correlation to the gap retest | status |
|---|---|---|---|---|---|---|---|---|
| **Gap retest** (`gap_or_retest`) | gap ≥ 0.1 ATR sets the side; first 5m bar from 09:45 touching the 15-min opening range edge and closing beyond it; stop 0.35 ATR, 2R | 95 | 47 % | +9.0 (early-only +8.5, 63/yr) | 1.40 | +7.2 on 135 | — | live/dry configs; **+ take/skip model +16.1 vs +10.5 (788 of 1,131), + retests by 11:30 only** |
| **10:00 pair** (`pdm_mom`/`pdm_gap`, `pd_source both`) | at the 10:00 close, straight path (eff ≥ 0.55), gap side or 45-min momentum side, stop 0.25 ATR, 2R (1R on the 25K) | ~50 | 46-50 % | +14.3 / +11.2 | 1.74 / 1.65 | +2,448 pts on 53 (mom) | 0.2-0.36 | `tradeify_pd25k` dry (1R, presence trade) |
| **ORB-15 gap side** (`orbx15_gap`) | 1m close beyond the 09:30-09:44 range in the gap's direction, stop 0.25 ATR, 3R, last entry 11:30 | ~119 | — | +6.8 | — | +12.3 | **0.78 (same trade)** | `lucid_orb15gap` dry |
| **Initial-balance break** (`ib_break`) | first 5m close beyond the 09:30-10:30 range on the gap side | 83 | 47 % | +4.2 (+6.7 gap-side variants) | 1.22 | +3.6 on 203 | 67 % shared days, +0.65 on the others | NOT adopted (same trade, later entry) |
| **European-close continuation** (`eu_close_cont`, mode `sess_cont`) | at 11:30 go with the 09:30→11:30 move ≥ 0.3 ATR, stop 0.3 ATR, flat 15:55; VIX-rise skip | ~70 | 49 % | +7.65 full history (+5.2 to 2024) | 1.34 | +23.1 on 140 | **0.17**, +28 pts/trade on non-gap days 2025-26 | paper twins `eu_close_cont`, `__vix` (from 2026-11-03) |
| **5m flag + VWAP slope** (`fr_vwd`) | the /flags bull flag (pole ≥ 4× bar, pullback 15-50 %) breaking with the day, VWAP up ≥ 0.2 SD over 30 min, ≤ 2/day | ~27 | 54 % | +10.9 | 1.68 | +29.3 | 0.1-0.2 | paper twin `sig_flag_5m__vwd` |
| **Weakness × VIX day long** (`weak_day_long`) | yesterday closed weak (IBS ≤ 0.3 / any-weakness) and VIX ≥ 20 → buy the 09:30 open, sell 15:55, no stop (+1 unit at VIX ≥ 25) | ~33 | — | +13.2 ($53/MNQ) | 1.60 | 14/16 yrs | ≈ 0 | `tradeify_combo` / `_es` dry |
| **VWAP book** (`vwap_level`) | VWAP-slope side, wick / wick-break / leave / EMA-cross entries at VWAP or ±1 SD, level stop, hold to 15:55, day cap | daily | — | +3.9 pts/session OOS; loses on no-gap days (−3.0), wins on gap days (+8.4) | — | — | 0.2-0.36 | `lucid_vwap`, `tradeify_vwap` dry |
| Noise-band momentum (Zarattini) | published rule, validated | ~0.9/day | — | +0.7 / +5.2 / +1.8 pts per session by era | — | 2026 YTD −9 | same family | not built |

**Adopted overlays:** conviction score (gap, overnight move, 09:49 close position, move ≥ 0.35 × range → skip ≤ 1, ×2 at 4) and VIX-change
sizing (fell ≥ 3 % ×2, rose ≥ 3 % skip) on the gap bases (+22.8 vs +14.1 pts/traded day) — **but inside a $1,000-2,000 trailing-drawdown
account the ×2 days add ruin faster than edge (2026-11-01 amendment 3): on prop accounts use the skips, not the size-ups.**

## B. Personal-account-only (overnight / multi-session, illegal on every prop product here)
Overnight long 18:00 → 07:30 (t 4.7, no stop), Monday long (hold_dow), the multi-session weakness holds (`wc_*`, `ds*_xup`, `fear18_*`:
PF 1.5-3, 15/17 years), the conviction-sized weakness×VIX book (`docs/strategy_weakness_vix_book.md`). True diversifiers (corr ≈ 0).

## C. The whole prop-legal book, no rules
1 MNQ per leg (pair 2): **$9,772/yr 2019-26**, max drawdown $4,505, worst day −$1,348; ≈ $750/yr in 2011-18 (the book is a 2018+ phenomenon).
86 % of all 2-month windows since 2019 positive, median +$1,500. Mean ≈ **$45 per session**.

## D. What the prop math says (2026-11-01, all pre-registered, chosen on 2019-24, read on 2025-26)
- One strategy on a 25K Daily: first payout median ~7 months; ≤ 3 mo 1-2 %.
- Whole book on a 25K: worse (eval fails 45-64 %). Bigger tiers (50K-150K Select Daily) do not buy speed: ≤ 2 mo ≤ 7 % everywhere.
- No-buffer products (Lucid Flex 50K, Select Flex 50K) at 1 MNQ/leg: best EV per $ (+$250-400/start), ≤ 6 mo 43-44 %, ≤ 12 mo 53-55 %.
- The 3-month ceiling on $300-400: **≈ 35 % long-run / 44-52 % recent** — Lucid Flex 50K, **one position a day** (first leg to fire),
  eval 4 MNQ/leg (or the DP sizing table: 4-6 when behind/early, 2-3 near the target), funded 1/leg (DP: 4 until positive, then 1),
  4 attempts. Budget lost 18-35 %. Instant-funded 25Ks (20 % consistency, one shot) are worse (19 % ≤ 3 mo, blown ~50 %).
- Every attempt to raise $/session with the data we own (take/skip on the other legs, thesis exits, regimes, confluences, 1-5m systems,
  calendar, cross-market, GMM regimes, published ORB/VWAP/CHoCH rules) has failed its gates since 2026-10-16.

## E. Dead ends (do not re-run) — see research/README.md for the row of each
1-3 minute systems of every kind; Heikin-Ashi; reversal/fade sets; ≥ 70 % win-rate shapes; confluence stacks on flags; calendar anomalies;
last-half-hour; BTC transfer; day profit locks; stop-after-first-loss; big-gap tails; night-VWAP reference; opex afternoons; initial-balance
width; session-move entries other than 11:30; Market Profile value area / 80 % rule; 4h CHoCH; pre-FOMC drift; GMM "positive controls";
Zarattini ORB-5; VIX-timed starts (too few recent starts); parallel accounts (they share days).
