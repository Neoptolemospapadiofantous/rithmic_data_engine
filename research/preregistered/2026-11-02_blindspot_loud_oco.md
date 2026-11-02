# 2026-11-02 — Blind spot 3: OCO stop-order bracket on FORECAST-loud days (BEFORE the run)

**Why (who is forced):** on days the open already says the range will be large, a move of a fraction of the expected range
away from the open triggers stop orders and forced de-risking that carry it further; a resting stop-entry bracket fills AT the
level, which edge_lab cannot model (it fills at the next bar's open, direction known in advance). Direction is never forecast —
the bracket lets the market choose. Ledger cascade / noise-band are realised-move momentum with market entries, ungated by a
range forecast.

**Rule (loud days only):** at 09:45 place buy stop U = 09:30 open + m·P and sell stop D = open − m·P (OCO), live 09:45–12:00.
Fill at max(U, bar open) / min(D, bar open); a bar touching both levels = no trade that day. Stop = entry ∓ m·P (inside the bar,
counted before the target), target rr·R or none, flat 15:55. One trade a day. Cost 1.0 pt (includes stop slippage).
**Grid:** m ∈ {0.2, 0.3} × rr ∈ {2, none} → 4 variants. Reported but NOT a variant: the same on quiet / mid days.
Method and pass bar: 2026-11-02_blindspot_common.md.

## Result (2026-11-02, run once incl. holdout) — FAIL at controls (random day 93.5 % < 95 %)
IS: m 0.3 no target best, 71/yr, WR 38.8 %, +4.22, PF 1.17, 8/13 years. WF 2011-07→2024: 73/yr, WR 36.9 %, +2.47 net, PF 1.11,
7/13 years; eras +716 / +197 / +1,426 (all > 0); direction 95.5 % (pass), random day 93.5 % (fail; control = same minutes,
opens, time exit on another day of the month). Holdout 114 trades, WR 37.7 %, +2.18, PF 1.03. The range forecast is NOT the
edge: the same bracket on forecast-MID days does better (WF +3.64, PF 1.20, 9/13 years, direction 98 %, random day 92.5 %),
quiet days +1.98. It is the known open-momentum family (cascade / noise band) with a stop-entry fill — consistent, thin, and
fading in 2025-26. Scratch audit_space/t3.txt.
