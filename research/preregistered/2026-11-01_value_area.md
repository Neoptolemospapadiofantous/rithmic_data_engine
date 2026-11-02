# 2026-11-01 — Prior-day value area as a TRIGGER (online round 2, item E; the two paywalled SSRN papers approximated)

Written BEFORE the run. edge_lab already carries yesterday's RTH volume profile (`ppoc pvah pval`: busiest price, 70 % value area,
volume spread over each 1-minute bar's range); it has only been used as a filter (2026-10-18 indicator test). Two published claims:
**E1 value-area breakout** (Alqaydi 2026 on NQ, Howard 2026 on ES, TradingView "Value Area Breakouts"): a 5-minute close beyond
yesterday's VAH / VAL continues. Spec `va_break`: scan 09:35–14:00, first completed 5m bar closing above pvah (below pval) with the
previous 5m close inside the area; variants: RVOL ≥ 1 filter on/off, stop = back inside at the POC (`sp 1`) or 0.25 ATR (`sp 0`),
target 2R or hold to 15:55 (`rr 2 / 0`). 8 variants.
**E2 the Market Profile "80 % rule"** (Dalton; retail Market-Profile canon): when the day OPENS outside yesterday's value area and
price trades back inside it (two consecutive 5m closes inside), it fills the area to the other side ~80 % of the time. Spec `va_80`:
open > pvah (< pval), scan 09:35–13:00 for two 5m closes inside, direction toward the far side, target the far side of the area
(reported as R via `tgt_atr` variants? — no: target = the far side, expressed as the distance (px − pval) / stop for longs), stop
0.25 / 0.5 ATR, flat 15:55. 2 variants, plus `rr 2` as a fixed-target control (4 total).
PASS = edge_lab PASS. Both are new-trigger ideas, not filters, so the standard pipeline applies unchanged.

## Results (data/edge_lab/reports/va_break.md, va_80.md)
**E1 `va_break` FAIL at WALK-FORWARD** — 1,060 OOS trades, −2.59 pts/trade net, PF 0.87; beats random direction in 0 % of seeds (the
break is the wrong side — fading it would have won), 0/7 robustness, ES −984 pts. In-sample the best of 8 variants is +0.10 pts/trade
(t 0.08); the RVOL filter and the POC stop both make it worse. A close beyond yesterday's value area is the start of a fade, not a run.
**E2 `va_80` FAIL at WALK-FORWARD** — 622 OOS trades (38/yr), +0.65 pts/trade net, PF 1.03, t 0.25, win 48 %; random direction 67 %,
random day 84 %; 2010-18 −1.63, 2019-22 +3.31, 2023-26 +0.05; ES does not confirm (−466). The "80 % rule" fills the area at about the
rate a coin flip would on these stops. Not adopted. The two paywalled papers remain unread, but the shape they describe is dead here.
