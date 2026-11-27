# 2026-11-03 — Is crypto open interest tradeable? (BTC / ETH perpetuals, Binance 5-minute OI, 2021-12 → 2026-10)

Written BEFORE the OI data finished downloading and before any of it was looked at. Founder: "can we test it if it is profitable"
(after "get all open interest from as many exchanges"; screenshots: Velo OI / funding / CVD). Research only — the founder's live rule is
NQ only. Program `research/programs/crypto_oi_test.py`.

## Data
OI: data/oi/binance/<SYM>.csv (data.binance.vision `metrics`, 5-min, UTC; columns oi_coins, oi_usd, top-trader long/short ratios, taker
long/short volume ratio). Price: data/edge_lab/cache/<SYM>.csv (1-min, epochs are ET WALL CLOCK → OI times are converted UTC → America/
New_York wall clock before joining). Other exchanges are not in this test (history only on Binance / partly Bybit); Binance is ~35 % of
BTC perp OI, and the live six-venue snapshot is for later.

## Hypotheses (rules fixed now; decisions on the hour, 24/7; one position at a time per hypothesis; time exit, no stop)
H1 PRICE × OI QUADRANT (the screenshot reading): over the last 4 hours, price change dp and OI change doi (%), both above the 80th
   percentile of their own absolute values over the previous 90 days → (up, up) "new longs" LONG · (down, up) "new shorts" SHORT ·
   (up, down) "short covering" SHORT · (down, down) "long liquidation" LONG. Hold 4 h. Each quadrant reported; judged combined.
H2 OI FLUSH (liquidation cascade): 1-hour OI change below the 1st percentile of the previous 90 days → trade AGAINST the last hour's price
   move. Hold 4 h and 12 h (two reads).
H3 CROWDING: top-trader long/short ratio (positions) 30-day z-score ≥ +2 → SHORT, ≤ −2 → LONG (contrarian). Hold 12 h.
H4 TAKER FLOW EXTREME: 1-hour mean taker long/short volume ratio in the top / bottom 2 % of the previous 90 days → FADE it. Hold 4 h.
5 reads per coin (BTC, ETH) = 10.

## Cost
Main: 0.12 % of notional per round trip (Binance futures taker 0.05 % × 2 + 0.02 % slippage). Shown: 0.06 % (maker-ish). Funding is NOT
charged (holds ≤ 12 h; a funding payment is ~0.01 % per 8 h) — noted as a small omission.

## Periods / bar (fixed now)
Fit-free (all thresholds are trailing), so the whole span is out of sample; reported 2022-23, 2024, 2025-26. PASS if net of 0.12 %:
t ≥ 3, PF ≥ 1.2, mean > 0 in all three periods, random-direction control ≥ 95 % (400 draws), ≥ 30 trades a year; and the result holds on
BOTH coins for the same hypothesis. Multiple testing: 10 reads → t ≥ 3 is roughly a 5 % family bar.

## Results (appended after the run)
BTC run 2026-11-03 ~09:55 ET (out/crypto_oi_btc.txt; 2021-11-30 → 2026-10-16, the price cache's end). ETH pending its download.

**BTC: FAIL, 0 of 5 hypotheses** at 0.12 % round trip.
| hypothesis | trades/yr | gross | net (taker) | net (maker 0.06 %) | t | random-direction |
|---|---|---|---|---|---|---|
| H1 price × OI quadrant, 4 h | 325 | +0.092 % | −0.028 % | +0.032 % | −0.78 | **99 %** |
| H2 OI flush, 4 h / 12 h | 76 / 68 | +0.012 / −0.060 % | −0.108 / −0.180 % | | −1.3 / −1.6 | 58 / 28 % |
| H3 top-trader crowding fade, 12 h | 105 | −0.037 % | −0.157 % | | −1.86 | 33 % |
| H4 taker-flow extreme fade, 4 h | 353 | −0.029 % | −0.149 % | | −6.96 | 10 % |
The one real signal: the price × OI quadrant DOES pick direction (beats random 99 %; "new longs → long", "new shorts → short",
"long liquidation → long" each ~+0.10-0.13 % gross per 4 h) — but that is smaller than a taker round trip (0.12 %). With maker fills
(0.06 %) it nets +0.03 % per trade, which is too thin to be reliable (limit fills miss the moving trades). "Short covering → short" is the
weak quadrant. Fading OI flushes, crowding and taker extremes loses even before cost.

### ETH + both coins (2026-11-03 ~17:00 Cyprus; out/crypto_oi_both.txt; ETH OI complete to 2026-11-02, price cache to 2026-10-16)
There is no ETHUSDT.csv price cache; ETH price = exp(ETHLOG.csv / 10000) (ETHLOG = 10000 × ln price, same rows — checked on BTC:
exp(BTCLOG/1e4) = BTCUSDT to the cent). `crypto_oi_test.py` gained `load_px()` for that; the BTC numbers above reproduce exactly.

**ETH: FAIL, 0 of 5. PASS on both coins: none.** The BTC quadrant signal does NOT carry over to ETH.
| hypothesis (ETH) | trades/yr | gross | net (taker) | net (maker 0.06 %) | t | random-direction |
|---|---|---|---|---|---|---|
| H1 price × OI quadrant, 4 h | 317 | +0.023 % | −0.097 % | −0.037 % | −2.05 | 69 % |
| H2 OI flush, 4 h / 12 h | 82 / 76 | +0.036 / +0.020 % | −0.084 / −0.100 % | | −0.87 / −0.70 | 58 / 57 % |
| H3 top-trader crowding fade, 12 h | 115 | +0.179 % | +0.059 % | +0.119 % | +0.50 | 92 % (2024 and 2025-26 negative) |
| H4 taker-flow extreme fade, 4 h | 365 | +0.055 % | −0.065 % | −0.005 % | −2.19 | 98 % |
ETH quadrants: "new longs → long" +0.142 % gross (the only quadrant positive on both coins), "new shorts → short" −0.090 %, "long
liquidation → long" −0.035 % — i.e. two of BTC's three good quadrants reverse on ETH. Pooled both coins, H1 gross +0.056 % per 4 h,
net −0.064 % (taker), −0.004 % (maker). ETH's H4 taker fade beats random 98 % but is +0.055 % gross, under even the maker cost.
Timing note: the program takes the decision price from the 1-min bar that STARTS at the hour (bars are start-stamped), a one-minute
look-ahead; the funding program re-measures H1 with the bar that ends at the hour (H1′): BTC +0.095 % gross (was +0.092 %), ETH +0.016 %
— the look-ahead does not matter. Maker-fill realism: preregistered/2026-11-03_crypto_funding.md.
