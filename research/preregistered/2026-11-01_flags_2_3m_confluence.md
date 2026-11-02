# 2026-11-01 — 2- and 3-minute flags with more confluences (founder: "what about 2-3m flags but with more confluences")
Written before the run. Base = the 5-min trend flag (flag5_trend: pole = close 7 bars ago − close 13 bars ago ≥ m × ATR, flag = the 5 bars
before the last ≤ 0.6 × pole, break = last bar closes beyond the flag; with the day: straight path ≥ 0.55, price on the open's and VWAP's
side), rebuilt on tf 2, 3 and 5 minutes, entries 09:45–15:00, stop beyond the flag + 1 tick, targets 1.5R / 2R, flat 15:55, m ∈ {0.1, 0.2, 0.3}.
Confluences (each as a filter; d = trade direction), then votes: ANY2 = at least 2 of {slope, gap, vixfall, ema, level}, ANY3 = at least 3:
| key | confluence | expression |
|---|---|---|
| slope | VWAP 30-min slope with the trade ≥ 0.2 SD | d*(vwap − lag(30,vwap)) ≥ 0.2·vsd |
| gap | overnight gap on the trade's side (≥ 0.1 ATR) | !rollwin && abs(gap) ≥ 0.1 && sign(gap) == d |
| vixfall | VIX fell ≥ 3 % yesterday | vixc1 ≤ −0.03 |
| ema | EMA 9 > EMA 21 on the flag's timeframe, with the trade | d*(ema(tf,9) − ema(tf,21)) > 0 |
| level | the flag's pullback extreme within 0.15 SD of VWAP or VWAP ± 1 SD | as fr_lvl |
| early | entry window 09:45–11:00 only | t ≤ 660 |
| first | first break of the day (max_trades 1) | — |
Discovery 2010-07 → 2024-12 (edge_lab gates), holdout 2025-26 once. ADOPT = PASS, better than the same-tf base per trade, holdout > 0.
3 tf × 9 variants = 27 tests → luck bar t ≈ 2.6. Prior: 2-5m flags "change nothing" on the plan (2026-10-19); 5m flag + slope ADOPTED (10-31).

## Results (edge_lab fc*; holdout = same specs to 2026-10-16)
2-minute: nothing passes (base +1.8 PF 1.12, every confluence FAILS controls; best slope +3.7 PF 1.24; 2025-26 +4 … +8 on 52-80 trades).
3-minute: base fails robustness (+5.0); any3 PASS +7.0 PF 1.46 but 2025-26 +1.4 (31); early PASS +10.4 but 2025-26 −10.2 (24) → neither holds.
5-minute: everything passes 2010-24; the stack any3 (≥ 3 of slope/gap/vixfall/ema/level) +14.5 PF 2.12 win 59 % but 2025-26 +3.6 PF 1.10
(22) — the stack is mostly the gap + vixfall confluences, which ≈ 0 recently; any2 +8.1 → +7.8 (38) holds; slope alone +9.3 → +29.3 (29)
remains the best single confluence; vixfall +15.0 → +12.0 (11). Verdict: the flag edge lives on the 5-minute chart; 2-3 m flags are
noise; more confluences raise 2010-24 numbers and win rate but do not survive 2025-26 except slope (and any2 as a weaker version).
