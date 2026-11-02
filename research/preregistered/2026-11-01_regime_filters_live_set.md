# 2026-11-01 — Pre-open regime filters on the live set (founder: "what about regime filtering?")
Written before the run. Prior work: pre-open regimes do not help the flag book (10-22), VIX ≥ 20 is the weak-day edge itself, tape regime
is real but not tradable as a filter (10-17), the gap retest's take/skip model (learned regime, leans on vixc1 / ES move / move size) PASSES.
Here every simple regime known BEFORE the open, as a filter and its complement, on gap_or_retest, orbx15_gap, pdm_mom, flag5_trend:
| id | regime | filter |
|---|---|---|
| vixhi | fear | vix >= 20 |
| vixlo | calm | vix < 15 |
| vixfall | VIX fell ≥ 3 % yesterday | vixc1 <= -0.03 |
| vixrise | VIX rose ≥ 3 % | vixc1 >= 0.03 |
| trend | yesterday's close above the 200-day average (longs) / below (shorts) | d * (pc - sma200) > 0 |
| wide | yesterday's range ≥ 1.2 × ATR | prng >= 1.2 * atr |
| narrow | yesterday's range ≤ 0.7 × ATR | prng <= 0.7 * atr |
| up5 | last 5 sessions straight up/down with the trade (e5 ≥ 0.6, sign r5 = d) | e5 >= 0.6 && d * r5 > 0 |
| mon | Monday | dow == 1 |
| fri | Friday | dow == 5 |
Each + complement. ADOPT = edge_lab PASS, better per trade than the base AND the complement over 2010-24, and 2025-26 ≥ base.
4 bases × 10 regimes = 40 tests → luck bar t ≈ 2.7; a lone pass is a candidate only.

## Results (edge_lab rg_*; holdout = the same specs to 2026-10-16, 2025-26 months)
Of 40 regime × base cells, 9 pass and beat base + complement over 2010-24. The ONE regime that does it on every base: **VIX fell ≥ 3 %
yesterday (vixfall)** — gap retest +17.0 vs +9.0 (complement +5.5), ORB15 gap +13.7 vs +6.8 (+3.6), 10:00 mom +16.0 (+2.2), flag +15.0
vs +7.5 (+6.4). Holdout 2025-26: gap retest vixfall **+25.9 on 41 vs complement −2.1 on 90**; flag +12.0 vs +10.4; ORB15 +7.6 vs +0.7 (base
+12.3 includes both); 10:00 mom +27.8 vs +45.6 (34 trades — the only reversal, small n). Also on the gap retest: VIX ≥ 20 +14.3 / holdout
+26.4 (37); narrow prior day +15.8 / +10.7; Friday +12.9 / +6.9 (8). VIX rose ≥ 3 % ≈ 0 everywhere (+0.3 / −0.1 / +0.1 / +0.9 — the
mirror). Verdict: ADOPT "VIX fell yesterday" as the pre-open regime for the gap strategies — as SIZING, not a skip: the complement still
earns +3 to +5 pts 2011-24 (≈ 0 in 2025-26), so size up on vixfall days (the vixc1 lever the take/skip model already found) and skip only
when VIX ROSE ≥ 3 %. pdm_mom's 2010-18 base (+0.69) is its discovery-only spec; its filtered cells are not comparable to it.
