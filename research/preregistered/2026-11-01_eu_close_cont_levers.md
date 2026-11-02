# 2026-11-01 — eu_close_cont before the build: the adopted levers and the overlap with the gap retest (founder: "do all")

Written BEFORE the run. `eu_close_cont` (11:30 ET, go with the 09:30→11:30 move ≥ k ATR, stop 0.3-0.5 ATR, flat 15:55) passed on
2026-11-01. Before it becomes a paper twin: (1) does the VIX-fall lever that works on every gap base work here? specs
`eu_close_cont_vf` (vixc1 ≤ −0.03) and `eu_close_cont_vr` (vixc1 ≥ +0.03), same rule; (2) overlap with the gap retest: share of
its trade days that are gap-retest days, same-direction share, P&L on days the gap retest did NOT trade (the diversification it adds),
daily P&L correlation. USEFUL (1) = vf ≥ vr + 5 pts/trade in 2010-24 AND 2025-26. (2) is descriptive: adopt as a separate leg only if
its P&L on non-gap-retest days is > 0 in 2019-24 and 2025-26.

## Results
(1) **VIX-fall USEFUL**: `eu_close_cont_vf` PASS +11.51 pts/trade (PF 1.59, 17/yr, eras +5.5 / +16.3 / +15.7) vs `eu_close_cont_vr`
FAIL −1.49 (PF 0.93, negative in every era). Same lever as on the gap bases → the paper twin and any live config take
`vix_size_fall −0.03 / vix_size_rise +0.03` (skip on a VIX-rise day, ×2 on a VIX-fall day where the account allows it).
(2) Overlap: 36 % of its trade days are gap-retest days (86 % same direction there), daily P&L correlation **+0.17**; on the days the gap
retest did NOT trade it earns +3.5 / +1.5 / **+28.0** pts/trade (2010-18 / 2019-24 / 2025-26) — positive in every era → a genuine second
leg, not a second entry into the same trade (unlike ib_break). Full history: 1,039 trades, +7.65 pts/trade, PF 1.34. ADOPT as paper twin.
