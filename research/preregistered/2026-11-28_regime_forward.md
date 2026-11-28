# Forward record: dealer gamma and the VIX family on the plan trades (pre-registered 2026-11-28, before any forward result)

Founder 2026-11-28: "do the forward recording for gamma and vix" — after gamma (flags +0.52 / +0.81 / +0.68 vs +0.34 / +0.30 / +0.48 R,
2010-19 p 0.42) and VIX (VIX9D strong in 2010-19, flat or reversed since) failed the bar on history but kept being near-misses.
Purpose: a clean out-of-sample test nobody has fitted. The definitions below are frozen now; the history is NOT pooled with the result.

## What is recorded, per session from 2026-11-06 (the day after the frozen lists end)
`research/programs/regime_forward.py record` (timer `regime-forward`, Tue-Sat 01:00 ET) → `data/regime_forward/regime.csv`:
- VIX, VIX9D, VIX3M closes of the session before (Cboe files, `scripts/vix_fetch.sh`).
- V1 VIX9D above the 66.7th percentile of its prior 250 sessions · V2 VIX above VIX3M · V3 VIX fell ≥ 3 % on the session before · V4 VIX ≥ 20.
- G dealer gamma NET from the NQ options known at 09:00 ET (the measure of 2026-11-28_dealer_gamma_trades, quarterly NQ.OPT, all expiries of
  the front future); short gamma = NET at or below the 33.3rd percentile of the prior 250 sessions. NEEDS THE DAILY OPTIONS FILE — the
  download on disk ends 2026-11-09 (known for sessions to 2026-11-10); later sessions stay "unknown" until a daily pull exists.
- Sessions 2026-11-06 → 2026-11-26 were filled in on 2026-11-28 (`backfill` = 1) from values that were all published before each session
  opened; from 2026-11-27 on each row is written the night after the session.
Trades: the refreshed lists (`scripts/trade_lists_refresh.sh`): deployed flags, 10:00 hold, cascade, weak-day long. R as the history tests.
`regime_forward.py report` → `data/regime_forward/report.md` (counts only until the judgement).

## Judgement — once, on the first report after BOTH: 2027-05-28 and ≥ 60 forward flags in each group of G
For each regime, flags only (the other lists are printed):
- hypothesis: flags earn more when G (short gamma) is on, and when V1 is on.
- PASS for G or V1: kept − rest > 0 and a one-sided random-drop p ≤ 0.10 (3,000 draws, seed 20270528) — a forward pass; then and only then a
  sizing test on the account is pre-registered.
- V2, V3, V4: printed, no verdict (each already failed on history; recorded so their forward record exists).
If G never reaches 60 forward flags in each group (no daily options data), G is reported as "not judged", not as a fail.
No rule, book or size changes from this record before the judgement.

## Amendment 1 (2026-11-28, founder: "do the cboe one" → Cboe's option-chain files are behind a bot check, not used → "try the nasdaq one")
New reading N, recorded from session 2026-11-30 on (no history exists): `research/programs/nasdaq_gamma.py`, timer `nasdaq-gamma`
Mon-Fri 08:40 ET, downloads the QQQ and NDX option chains from Nasdaq.com's public option-chain API (every expiry to +60 days, weeklies and
same-day included; open interest and quotes of the previous close), keeps the raw snapshot (`/media/…/regime_forward/nasdaq_chains/`,
≈ 220 KB a day) and writes one row per session to `data/regime_forward/nasdaq_gamma.csv`. Implied volatility from the quote midpoint
(Black-Scholes, rate 0, PM settlement; no usable quote → that expiry's median), gamma × open interest × 100 × spot² × 1 % = dollars of
hedging per 1 % move; calls positive, puts negative (dealers long calls, short puts), QQQ and NDX added.
N on = the summed dollar gamma of options expiring within 35 days is BELOW ZERO (a fixed sign rule, because there is no history for a
percentile). Judged with G and V1 on the same date and the same rule (flags better when on, one-sided random-drop p ≤ 0.10, ≥ 60 forward
flags in each group). First snapshot taken 2026-11-28 01:09 ET (chains as of 2026-11-27, for session 2026-11-30): −$1.65 bn per 1 %, on.
