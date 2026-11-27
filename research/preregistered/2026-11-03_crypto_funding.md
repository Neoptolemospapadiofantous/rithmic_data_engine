# 2026-11-03 — Crypto funding rate (+ maker-fill realism for the OI quadrant), BTC / ETH perpetuals, Binance, 2021-12 → 2026-10

Written BEFORE the funding history was downloaded or looked at. Founder: "test all" (follow-up to
preregistered/2026-11-03_crypto_open_interest.md). Research only — the founder's live rule is NQ only.
Programs: `research/programs/oi_download.py funding` (download), `research/programs/crypto_funding_test.py` (test).

## Data
Funding: data.binance.vision `futures/um/monthly/fundingRate/<SYM>/<SYM>-fundingRate-YYYY-MM.zip` → data/oi/binance/<SYM>_funding.csv
(calc_time UTC ms, interval hours, rate). A rate is KNOWN at its calc_time (it is the rate settled then). OI as in the OI prereg.
Price: data/edge_lab/cache BTCUSDT.csv / ETHLOG.csv (= 10000 × ln price), 1-min bars stamped at bar START, ET wall clock.
Timing (fixed now): a decision at hour h uses the close of the bar that STARTED at h − 1 min (the OI program used the bar starting at h,
a one-minute look-ahead — re-measured here as H1' with the corrected timing).

## Hypotheses (decisions on the hour, one position at a time per read, time exit, no stop)
F1 FUNDING EXTREME, CONTRARIAN: at the first hour at/after each settlement, rate STRICTLY above the 95th percentile of the previous 90 days
   of settled rates → SHORT; STRICTLY below the 5th → LONG (ties at the threshold are not extreme — the 0.01 % default rate is common).
   ≥ 200 prior prints required. Two reads: hold 8 h, hold 24 h.
F2 OI QUADRANT × FUNDING (H1' signals: 4 h price and OI change both above their trailing-90-day 80th percentile of absolute size; quadrant
   sides as in the OI prereg; hold 4 h). f = last settled funding rate, pct = its rank in the previous 90 days of settled rates.
   F2a NOT ALREADY CROWDED: new longs → long only if pct < 80; new shorts → short only if pct > 20; long liquidation → long only if
       pct ≤ 50; short covering → short only if pct ≥ 50.
   F2b CONTRARIAN TO FUNDING: take a long only if f < trailing 90-day median, a short only if f > it.
4 reads per coin (F1 8h, F1 24h, F2a, F2b) = 8.

## Cost / funding P&L
Main: 0.12 % of notional per round trip (taker 0.05 % × 2 + 0.02 % slippage); shown: 0.06 % (maker-ish). Funding paid/received is
CHARGED in every read (each settlement inside the hold: a long pays rate, a short receives it).

## Bar (same as the OI prereg)
PASS if net of 0.12 % (incl. funding): t ≥ 3, PF ≥ 1.2, mean > 0 in 2022-23, 2024 and 2025-26, random-direction control ≥ 95 %
(400 draws), ≥ 30 trades a year — AND the same read passes on BOTH coins.

## Maker execution realism (task 3, the OI prereg's H1 quadrant)
On the H1' signals: a resting limit at the decision price, and one 0.01 % better, counts as FILLED only if a later 1-min bar trades
THROUGH it (buy: low < limit; sell: high > limit) within 5 / 15 minutes after the decision. Exit at the 4-h mark at the bar close, maker.
Cost 0.02 % × 2, no slippage, funding charged. Reported: fill rate; gross and net per FILLED trade; net per SIGNAL with missed trades
at 0; and the gross of the MISSED signals (adverse selection: the moves the limit did not catch). The question: does the BTC +0.03 %
(maker 0.06 %) survive realistic limit fills? Judged descriptively (it already failed the bar at taker cost).

## Results (appended after the run)
Run 2026-11-03 ~17:05 Cyprus, `out/crypto_funding.txt`. Funding: 7,488 settled 8-h prints per coin, 2020-01 → 2026-10 (82 monthly zips
each, all 200 / zip, no challenge pages). Test span 2021-11-30 → 2026-10-15 (the price cache's end).

**FAIL, 0 of 8 reads; PASS on both coins: none.**
| read | BTC trades/yr | BTC gross / net (taker) / t / rand | ETH trades/yr | ETH gross / net (taker) / t / rand |
|---|---|---|---|---|
| F1 funding-extreme fade, 8 h | 85 | +0.091 / −0.029 % / −0.34 / 90 % | 78 | −0.142 / −0.262 % / −2.08 / 13 % |
| F1 funding-extreme fade, 24 h | 59 | +0.095 / −0.025 % / −0.14 / 69 % | 55 | +0.206 / +0.086 % / +0.32 / 74 % |
| F2a quadrant, not already crowded, 4 h | 226 | +0.089 / −0.031 % / −0.71 / 99 % | 196 | +0.111 / −0.009 % / −0.14 / 98 % |
| F2b quadrant, contrarian to funding, 4 h | 155 | +0.091 / −0.029 % / −0.53 / 94 % | 132 | +0.055 / −0.065 % / −0.84 / 76 % |
(funding charged in every read). The funding-extreme fade is all 2022-23 (24 h: +0.67 % BTC, +0.65 % ETH per trade) and negative in 2024
(BTC) and 2025-26 (both) — a bear-market artefact, not a rule. The funding filter (F2a) is the one thing that helps the quadrant on ETH
(+0.016 % → +0.111 % gross, beats random 98 %), but it removes ~40 % of trades and still nets −0.009 % at taker cost; on BTC it changes
nothing (+0.095 → +0.089 %).

**Maker execution realism (H1′ quadrant, limit traded THROUGH, 0.02 % × 2, funding charged):**
| | fill rate | filled net | missed signals' gross | net per SIGNAL (missed = 0) |
|---|---|---|---|---|
| BTC, limit at price, 5 / 15 min | 96.0 / 98.1 % | +0.050 / +0.049 % | +0.211 / +0.405 % | **+0.048 % (t 1.39)** |
| BTC, limit 0.01 % better, 5 / 15 min | 90.8 / 94.6 % | +0.049 / +0.051 % | +0.254 / +0.346 % | +0.044 / +0.048 % |
| ETH, limit at price, 5 / 15 min | 96.5 / 98.2 % | −0.029 / −0.028 % | +0.175 / +0.270 % | −0.028 % (t −0.60) |
Adverse selection is real — the 2-9 % of signals a limit misses are the big movers (missed gross +0.2-0.5 % vs +0.09 % filled) — but they are
few, so on BTC the maker edge survives realistic fills: +0.048 % per signal at the 0.04 % maker round trip (the +0.03 % in the OI prereg was
at 0.06 %). It is NOT significant (t 1.4 over ~1,500 signals), it is ~0 in 2025-26 (taker −0.067 % + 0.08 % ≈ +0.013 %), and the same rule
loses on ETH. Verdict: no tradeable crypto OI / funding rule; the BTC quadrant is a thin, coin-specific, fading effect.
Limits: Binance only (~35 % of OI), 1-min bars cannot see queue position (a trade-through is the conservative fill test), exits assumed maker.
