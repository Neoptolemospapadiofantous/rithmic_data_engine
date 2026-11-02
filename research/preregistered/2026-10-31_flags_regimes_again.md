# 2026-10-31 — Flags × regimes, again, with today's tools (founder: "can we test again the flags with regimes")
Written before the run. Base: research/ideas/flag5_trend.json (5-min trend flag breakout with the day, NY 09:45–15:00, stop beyond the
flag, 1.5/2R). Prior verdicts (README ledger): no pre-open regime filter helps the flag book; 2 micros when WITH the gap passes as sizing;
NQ flags flat 2025-26. New here, each as a filter with its complement, 2010-07 → 2024-12 gates then 2025-26 once:
| id | regime | filter |
|---|---|---|
| fr_gap | trade with the 09:30 gap (≥ 0.1 ATR) | !rollwin && abs(gap) >= 0.1 && sign(gap) == d |
| fr_vwd | VWAP 30-min slope with the trade ≥ 0.2 SD | d * (vwap - lag(30, vwap)) >= 0.2 * vsd |
| fr_vix | fear (prior VIX ≥ 20) | vix >= 20 |
| fr_sma | trade on the side of the 200-day average (prior close) | d * (pc - sma200) > 0 |
| fr_rv | heavy volume (RVOL ≥ 1.2) | rvol >= 1.2 |
Plus on the base (full range to 2026-10-16): edge_lab `meta` (take/skip model) and `exits`.
ADOPT a filter = edge_lab PASS, better per trade than base and complement, 2025-26 ≥ base. ADOPT meta/exits = their own gates.
5 filters → a lone pass is a candidate.

## Amendment 1 (founder mid-run: "we use the vwap and SD as places of interaction and demand") — added BEFORE these runs
| id | test | filter |
|---|---|---|
| fr_lvl | the flag's pullback extreme (bull: low of the last 5 bars before the break; bear: high) sits within 0.15 SD of VWAP, VWAP+1 SD or VWAP−1 SD | min(abs(x − vwap), abs(x − vwap − vsd), abs(x − vwap + vsd)) <= 0.15 * vsd |
| fr_lvl_vwd | the level touch AND the VWAP slope with the trade | both |
(+ complements). Same adoption rule. (VWAP / SD at the decision bar, not at the touch — an approximation, stated.)

## Results (2011-24 / 2025-26 pts per trade, walk-forward to 2026-10-16)
base flag5_trend +7.5 PF 1.53 / +3.9 PF 1.11 (44) · **fr_vwd +9.3 PF 1.63 / +29.3 PF 2.01 (29); complement +6.0 / −40.8 → ADOPT (best of 5)**
· fr_gap +13.4 PF 2.14 win 60 % / +0.2 (21) → fails 2025-26 · fr_sma +8.4 / −4.3 fail · fr_vix, fr_rv fail controls · fr_lvl +11.5 PF 1.94 /
−15.1 (10) fail · fr_lvl_vwd +11.9 PF 1.85 / +20.3 (10) → passes the rule on a tiny holdout; candidate. meta (take/skip) and exits: fail
on flag5_trend and on fr_vwd.
