# 2026-11-01 — Other pre-open signals like the VIX change (founder: "are there any other signals like the vix?")
Written before the run. On gap_or_retest and orbx15_gap, each as filter + complement (edge_lab, 2010-24 gates, 2025-26 once).
| id | signal (all known before 09:30) | filter |
|---|---|---|
| vixc5 | VIX fell ≥ 5 % over 5 days | vixc5 <= -0.05 |
| vixpctlo / vixpcthi | VIX in its bottom / top third of the past year | vixpct <= 0.33 / vixpct >= 0.67 |
| vtslo | term structure calm (VIX / VIX3M ≤ 0.9) | vts <= 0.9 |
| vtshi | term structure stressed (≥ 1.0) | vts >= 1.0 |
| vvixlo / vvixhi | vol-of-vol below 90 / above 110 | vvix <= 90 / vvix >= 110 |
| skewhi | SKEW ≥ 140 (tail hedging heavy) | skew >= 140 |
| y10fall / y10rise | 10-year yield fell / rose ≥ 5 bp yesterday | y10c <= -5 / y10c >= 5 |
| usdfall / usdrise | dollar index fell / rose ≥ 0.3 % | usdc <= -0.3 / usdc >= 0.3 |
| onwide | overnight range ≥ 0.6 ATR | (onh - onl) >= 0.6 * atr |
| ontight | overnight range ≤ 0.3 ATR | (onh - onl) <= 0.3 * atr |
| bigprev | yesterday's return ≥ 0.7 ATR in the trade's direction | d * pret >= 0.7 |
ADOPT = PASS, better than base and complement over 2010-24, 2025-26 ≥ base. 2 bases × 15 = 30 tests (luck bar t ≈ 2.6).
Macro series (vvix, skew, y10c, usdc) start later than 2010 — a filter on them trades only where data exists; note n.

## Results (edge_lab vx_*; holdout = same specs to 2026-10-16)
ADOPT-level: **VIX fell ≥ 5 % over 5 days (vixc5)** — gap retest +10.8 vs complement +6.0 (2025-26 +21.8 on 43 vs −2.2 on 92); ORB15 +11.8
vs +4.6 (2025-26 +35.3 vs −0.4). Same lever as the 1-day fall, slower. **SKEW ≥ 140**: gap retest +15.5 vs +6.5 but 2025-26 +3.0 vs +8.7
(fails holdout); ORB15 +11.8 vs +6.0, 2025-26 +20.3 vs +7.2 — mixed, candidate only. VIX top third (ORB15) +8.1 vs +6.9, holdout +26 vs +20:
weak. FAIL: term structure, VVIX, 10-year change, dollar change, overnight range, yesterday's big move (all fail controls or ≈ base).
Reading: every signal that works is a VIX-FALL / vol-compression read; nothing outside the VIX complex adds anything.

## Amendment 1 — CBOE put/call ratios (free, cdn.cboe.com volume_and_call_put_ratios: total / equity / index, 2006-11 → 2019-10)
Written before looking at any result. Prior-day P/C ratio (the only pre-open version) joined to the gap retest and ORB15 walk-forward
trades 2011-19: R per trade by quintile of each ratio, and two fixed filters each with complement — fear: ratio ≥ its 1-year 80th
percentile; complacency: ≤ 20th percentile. Published prior: a high equity P/C (fear) precedes rebounds → favours LONG momentum trades;
no directional prior for shorts, so the test is directional (longs when fear, shorts when complacency) AND undirected (any trade).
ADOPT only if an effect is monotonic across quintiles AND holds in both 2011-14 and 2015-19 halves (no 2020+ data exists for it).
Results (out/putcall_signal.txt, 2011-19 only — the free CBOE file stops 2019-10 and the daily archive pages are 403): the TOP quintile
of the prior day's TOTAL put/call ratio (fear) earns +0.25 R/trade on the gap retest (193) and +0.37 on ORB15 (190), positive in BOTH
halves (+0.23/+0.26, +0.27/+0.42) and for longs AND shorts; the other four quintiles ≈ 0 (Q4 negative) → NOT monotonic, so by the rule
not adopted; recorded as a CANDIDATE in the same fear/vol family as VIX ≥ 20. Equity P/C similar but weaker; index P/C nothing.
Data sources checked for GEX: DoltHub post-no-preference/options (free; gamma/IV per contract but NO open interest; API times out),
optionsDX (free EOD monthly CSVs 2012-2023 for SPX/SPY/QQQ/VIX after a free-account checkout; greeks/IV/volume by strike, NO open
interest). Neither allows a true GEX; optionsDX would allow gamma-weighted VOLUME and IV-surface signals.
