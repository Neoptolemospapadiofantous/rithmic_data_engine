# 2026-11-01 — The NQ arsenal on BTC (founder: "can we test anything similar on BTC?")
Written before the run. Binance BTCUSDT perp 1-min 2020-01 → 2026-10 on a LOG scale (1 pt = 1 bp; edge_lab symbol BTCLOG, confirm ETHLOG),
cost 10 bp per round trip (taker both ways; results also read at 4 bp = maker). BTC trades 24/7, so the "session" is the US cash window
09:30–16:00 ET exactly as for NQ (edge_lab's day structure): gap = 09:30 vs the prior 16:00 close, overnight = 18:00 → 09:30. Prior BTC
verdicts: cascade / strong open fail (only an 18:00 anchor held weakly), standalone order-flow strategies fail, weekend→Monday fails.
Specs = the NQ specs with symbol swapped, parameters unchanged (no tuning): btc_gap_or_retest (0.35 ATR stop, 2R), btc_orbx15_gap,
btc_pdm_mom, btc_pdm_gap, btc_flag5_trend, plus btc_overnight (long at 18:00 ET, flat 07:30, no stop; and with a 0.5-ATR stop) and
btc_pair_1r (pdm_mom at 1R, the high-WR shape). Discovery 2020-01 → 2024-12 (edge_lab gates; min_trades 60 — fewer years), holdout 2025-26
once. PASS = edge_lab PASS and holdout net > 0 at 10 bp. 8 tests → luck bar t ≈ 2.4.

## Results — ALL 8 FAIL (2020-24, 10 bp cost; pts = bp per trade)
gap retest −5.6 (354, PF 0.90) · ORB15 gap +1.1 (497, 1.02, fails walk-forward) · 10:00 momentum −20.4 (50) · 10:00 gap +2.0 (184, 1.05, fails WF)
· flag +1.0 (44) · 10:00 pair 1R −11.1 (63) · overnight long −7.0 (672, 0.90) · overnight with 0.5-ATR stop +2.7 (306, 1.05, fails screen).
At maker cost (4 bp) every number rises by 6 bp and the picture is still ≈ 0: the US-session gap / opening-direction effect and the
overnight premium do NOT exist on BTC. Consistent with 2026-10-13/24 (cascade, order flow, weekend → Monday all fail on BTC).
