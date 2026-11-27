# 2026-11-05 — Skip gap-side flags on news days? (written before the run)

Founder: "how can we optimize the flags" → "without overfitting". ONE hypothesis, decided in advance; nothing is tuned.
H: arm D's gap-side flags earn less on scheduled-news days than on other days. News day = a CPI, NFP or PPI release (08:30 ET, before
the window) or an FOMC decision day (Postgres `calendar`, 2010-2026). Trades: research/programs/out/wick_flag_replay_D.csv (the bot's
rule, unchanged). Outcome: net R per trade at today's cost (own stop). The four kinds are REPORTED but not chosen between (that
would be four more looks); the decision uses the combined news set only.
Decision — skip news days only if ALL hold:
 (1) 2023-26 (never examined for this question): news-day net R ≤ 0 AND other-day minus news-day ≥ +0.2 R;
 (2) 2010-22: the same sign (other > news);
 (3) walk-forward 2016-26 (each year skips news days only if the earlier years show other − news ≥ +0.1 R) beats taking every flag
     by ≥ +0.03 R per trade pooled, and 20 shuffles of the news labels within each year beat it no more than once.
Otherwise news days stay in. A pass is forward-tested as a paper variant before any arm changes.

## Results
(appended after the run)
Run 2026-11-05 as written (out/flag_news_days.txt; 1,445 gap-side flags, 215 on news days).
2010-22: news +0.278 R (n 172) vs other +0.288 (n 958) — difference +0.01; 2023-26: news +0.499 (n 43) vs other +0.281 — news days
BETTER. Walk-forward skip rule: +0.000 R per trade; 10 of 20 label shuffles do as well. **FAIL — news days stay in.**
Reported only (not used, it would be choosing among four kinds after seeing them): FOMC days −0.64 R (n 18) / −0.49 R (n 10).
