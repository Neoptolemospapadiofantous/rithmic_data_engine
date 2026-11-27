# Should the session flag books skip news mornings? (pre-registered 2026-11-10)

Founder: "test all" — after the audit noted that the NY 08:30 session book has no news skip and traded the 2026-11-10 CPI release.
Program: research/programs/sess_news_skip.py → out/sess_news_skip.txt. Written BEFORE the run; never edited after (dated addenda only).

## Trades (the exact rule the /flags "Other sessions" panel and the flags_sess_* dry books use)
data/flags_forward/wick_flag_replay with config/lucid50flex_flags_wide_config.json overridden as in bot ui/routers/wickflags.py
`wickflag_sessions`: wf_gap false, wf_skip_news "", wf_risk_usd 0, qty 1, daily_loss_limit off; env TRAIL_R 0.5, TRAIL_ARM 0,
TRAIL_NOTGT 1. Windows (SESSION_WINDOWS): Asia 18:00 (entries 60 / flat 384 min), China/HK 21:30 (60 / 325), London 03:00 (60 / 385),
NY pre-market 07:00 (145 / 145), NY 08:30 (55 / 55) via SESS_START / SESS_LEN; NY midday (wf_from 120, wf_to 330) and NY last hour
(330, 380) in the normal 09:30 session. NQ and ES (data/edge_lab/cache), 2010-07 → 2026-11.
$ per trade = pts × point value (NQ $20, ES $50) − $5; R = (pts − 0.25 NQ / 0.10 ES) ÷ |entry − stop|.

## Day types (known before the window; a trade belongs to the trading day its window serves — Asia / China open the evening before)
CPI (config/skip_days/cpi.txt), PPI and NFP (data/edge_lab/cache/releases.csv), FOMC (fomc.txt), mega-cap earnings (a release in
research/programs/inputs_earnings/megacap_earnings_edgar.txt after the prior session's 16:00 and before that day's 09:30 — the engine's
wf_skip_news rule), NEWS = any of these, NONE = none of these. Types overlap except NONE.

## Question and PASS
For each window W and type X (7 windows × 6 types = 42 cells): net $/trade and R/trade on X days vs all days, 2010-19 / 2020-26 /
2025-26, ES. "Skip X in W" PASSES when: X-day net $/trade < 0 in BOTH 2010-19 and 2020-26, skipping X raises W's net $/yr in both
periods, and ES X-day net/trade < 0 too. With 42 cells and noisy small samples (CPI ≈ 12 days a year), ~2 cells may pass by chance —
a pass on a single window × type is reported as tentative unless the same type passes in a neighbouring window.
