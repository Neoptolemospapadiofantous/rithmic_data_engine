# Every fleet signal, scored only on "+10 points before −10" — pre-registered 2026-12-08 13:45 ET, before any run

Founder 2026-12-08: "I want many trades that we can get 10 points every time" → "run that search".
Every entry of every NQ paper strategy in the finished history (hist_trades: label nq_bars 2021-23, label nq_hist 2024-26; ~16 M entries,
~8,000 ids) is scored the same way, ignoring the strategy's own exit: from the OPEN of the minute after the entry minute, does NQ reach
+10 points in the trade's direction before −10 against it (1-minute bars, both in one bar = loss, unresolved after 240 bars = neither).
Break-even share of wins among resolved trades: 53.75 % at ideal cost (0.75 pt), 61.25 % at the fills the bot pays (2.25 pts).

Chosen on 2021-23, judged on 2024-26. Eligible: ≥ 300 resolved entries in each period (so "many trades" is part of the test).
PASS only if the strategy with the highest 2021-23 win share has ≥ 61.25 % on 2024-26 AND at least 5 of the top 10 do.
Printed: the distribution of win shares over all eligible ids in both periods, the top 10 chosen on 2021-23 with their 2024-26 result and
entries a day, the rank correlation between periods, win share by engine mode and by entry hour, and (marked hindsight) the best ids on 2024-26.
Known limits: 2021-23 entries come from 1-minute-bar replays, 2024-26 from order-by-order replays; the fleet's ids overlap heavily
(variants of one base share entries), so the top 10 are not 10 independent strategies.
Program research/programs/fleet_ten_points.py → out/fleet_ten_points.txt. Read-only on Postgres (one TEMP table in the session).
