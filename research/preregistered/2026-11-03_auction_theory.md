# 2026-11-03 — Auction market theory: composite volume profile (5m, look-back) + VWAP context → responsive and initiative trades

Written BEFORE the run. Founder: "test vwap with volume profile on the 5m looking back generating context and based on action house
[auction] theorem". The ledger has prior-day value area / 80 % rule / level entries / VA breakouts, but never the auction-theory CONTEXT:
a multi-session composite profile defining balance vs imbalance, "look above and fail", and acceptance. Program
`research/programs/auction_theory.py`.

## Context (built only from data before the decision)
- Composite profile: RTH 5-minute bars of the previous N sessions (N ∈ {3, 5, 10}); each bar's volume spread evenly over the price bins
  between its low and high (bin = 0.05 % of price). Composite POC, value area high/low (70 % of volume, grown from the POC).
- Session VWAP from 09:30 (5m typical price × volume).
- State at the open: BALANCE if the 09:30 open is inside composite value, IMBALANCE-UP / -DOWN if above VAH / below VAL.

## Setups (decisions on 5-minute closes 10:00-14:30 ET; entry at the next 5m bar's open; exits simulated on 1m bars, stop first)
1. **Responsive — look above/below and fail** (balance days only): a 5m bar trades above VAH and closes back inside value, with VWAP
   inside value → short; target the composite POC; stop = the probe's high + 0.05 ATR. Mirror at VAL. First signal of the day only.
2. **Initiative — acceptance outside value:** two consecutive 5m closes outside value (above VAH / below VAL) with the close on the same side
   of VWAP and VWAP rising / falling over the last 6 bars → go with it; stop = back inside value by 0.10 ATR (VAH − 0.10 ATR for longs);
   targets: 2R, or hold to 15:55.
3. **Open outside value, back into value with acceptance** (composite 80 % rule): imbalance-at-open days; two consecutive 5m closes back
   inside value → trade toward the far edge of value (target the other VA edge); stop = 0.10 ATR beyond the near edge.
Reads: setup 1 × 3 N; setup 2 × 3 N × 2 exits; setup 3 × 3 N = 15 reads.

## Cost — both views
REAL (judged): 1.36 pts per MNQ round trip charged at that day's price (+0.5 on stops), then shown at today's size: (gross − cost) × 307 / ATR.
v2 view (shown only): gross × 307 / ATR − 1.36 (today's cost on today's size). ATR = 14-session mean RTH range. Also in R.

## Bar (fixed now)
Candidate only if on 2011-24 at real cost: t ≥ 3.0, PF ≥ 1.2, mean > 0 in 2011-18 and 2019-24, holdout 2025-26 mean > 0, random-direction
control ≥ 95 % (same entry, mirrored stop/target on the same bars, 400 draws), ≥ 10 trades/yr. Also reported: PF, win rate, max drawdown at
1 MNQ (the founder's PF 2.5 / low-drawdown target).

## Results (appended after the run)
Run 2026-11-03 ~08:55 ET as written. Output `research/programs/out/auction_theory.txt` (3,842 sessions).

**No candidate — 0 of 15 reads.** (net pts/trade at real cost, t, PF, 2011-24; holdout)
| setup | best N | trades/yr | net (v2) | t | PF | random-direction control | holdout |
|---|---|---|---|---|---|---|---|
| 1 responsive (look above/below and fail → POC) | N5 | 51 | −5.42 (+1.92) | −1.75 | 0.85 | 75 % | −7.9 |
| 2 initiative (acceptance outside value + VWAP) | N10 2R | 157 | −3.30 (+3.03) | −1.10 | 0.94 | 87 % | −11.4 |
| 3 composite 80 % (open outside, back in → far edge) | N10 | 32 | +3.74 (+11.16) | +0.60 | 1.08 | **100 %** | +8.0 (PF 1.17) |
What it says: fading failed probes of composite value LOSES (win 27-31 %; the probe usually turns into a real move); going with acceptance
outside value is ≈ 0 before cost. The one interesting read is setup 3: its DIRECTION beats random 99-100 % at every N (re-entering value
does tend to traverse it), but the move is too small after cost — PF 1.01-1.08, and 2019-24 is negative at N10. Note the v2 column
(+11.16) is the ATR-scaled-cost trap again: early-era trades pay far more cost in ATR terms than today; judged on the real column.
