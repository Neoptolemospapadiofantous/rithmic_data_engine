# Marx (2026) opening-candle direction and opening volume — pre-registered 2026-12-06, before any run

Founder 2026-12-06: "go online to find more things we can test" → "test". Source: L. Marx, working paper 01 "The Opening Gap and
Intraday Breakouts in Nasdaq-100 Futures" (SSRN 7740185) and its public code (github LudwigJMarx/quant-research,
wp01-opening-gap-breakouts/qc/variants/main.py, candidate V51_relvol4). The author's own verdict: the candidate FAILS his registered
hurdle (deflated Sharpe 0.83 against 0.95) and loses in his 2015-19 test sample; it uses QQQ volume, and he reports that futures
volume selects other days. We only have futures volume. Both facts are stated here before the run.

## Part A — the rule itself on our NQ bars (replication with futures volume)
Opening range = 09:30-09:34 high / low. Direction = sign of the opening 5-minute candle (09:34 close − 09:30 open); no trade when 0.
Day traded only when RV4 ≥ 1, RV4 = volume 09:31-09:34 ÷ mean of the same over the prior 14 sessions. Entry: stop order at the
range edge on the candle's side (filled at the edge, or the bar's open when it opens beyond), from 09:35 to 11:30. Stop: the
opposite edge. Exit: the stop, else the 15:55 close. Cost 0.25 pt + 0.25 pt on the entry + 0.25 pt on a stop exit. Result in R
(net points ÷ range). Also printed: the same rule on days with RV4 < 1, and on the gap's side instead of the candle's side.
PASS only if mean net R > 0 with t ≥ 2 in EACH of 2011-14, 2015-19, 2020-26 AND better than the RV4 < 1 days in each.

## Part B — his day selection as a day filter on our flags
Flag list `flags_abkcfg_trades.csv`, the list-based Lucid Pro 50K model of day_filter_oos.py. Only flags entered at or after 09:35
are used in every row (the reading is known at 09:35). Judged: (B1) trade flags only on days with RV4 ≥ 1; (B2) only on days where
the opening candle points the gap's way; (B3) both. Periods 2011-08 → 2016-12, 2017-01 → 2021-10, 2021-11 → 2026-09.
RECOMMENDED only if the pass rate is ≥ every-day + 5 points in ALL THREE periods AND above the 95th percentile of 200 random day
sets of the same size in each.

VERDICT: PASS n of 4 / FAIL. Program research/programs/marx_open_volume.py → out/marx_open_volume.txt. Nothing changes the bot.
