# The flag day filter measured against the implied move (VXN) — pre-registered 2026-12-07, before any run

Founder 2026-12-07: "we using implied volatility?" → "test VXN".

Already closed and NOT re-run: a VXN gate on the evaluation (2026-11-29_vxn_eval_gate.md, FAIL: volatility changes speed, not pass
odds); VXN in the range forecast (2026-11-11_implied_vol_forecast.md: adds almost nothing next to the 9-day VIX). Correction to what
the founder was told today: VXN was NOT untested. The one question left is the yardstick of the LIVE day filter.

Live filter (2026-12-06_eval_from_962.md 1a): flags only when |09:30 open − prior close| ÷ ATR14 is under its 250-session median,
and the session is not in expiry week. ATR14 looks backward. Here the yardstick is the market's own expected move:
EM = prior RTH close × prior VXN close ÷ 100 ÷ √252 (Cboe VXN daily history, data/regime/VXN_History.csv, prior session's close only).

Same frame, same account state as eval_from_962.py (balance −$220.00, level −$1,182.20, 20 MNQ, limit 40, ≤ 2 flags; starts MAIN
2021-11-26 → 2025-10-31, RECENT 2025-11-03 → 2026-09-30); its code is run unchanged.

## Judged: 3 variants
- V1: |gap| ÷ EM under its 250-session median AND not expiry week (the live rule with EM in place of ATR14).
- V2: |gap| ÷ EM under its 250-session median, expiry week allowed.
- V3: |gap| under 0.5 × EM AND not expiry week (a fixed share of the implied move, no median).
A variant REPLACES the live filter only if ALL hold: passes within 40 sessions at least +3 points above the LIVE filter (1a) on MAIN
and on RECENT; ≥ BASE (no filter) in 4 of 5 start years; the mean of MAIN and RECENT above the 95th percentile of 200 random day
sets of the same size. Printed: how many flag days the two yardsticks share.

VERDICT: PASS n of 3 / FAIL (keep the live filter). Program research/programs/gap_vs_implied_move.py → out/gap_vs_implied_move.txt.
Read-only; nothing here changes the bot.
