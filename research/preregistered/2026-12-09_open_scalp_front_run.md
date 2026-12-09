# The open scalp, FRONT-RUN: in at the breakout price, small stop, ATR-sized target, high-ATR only — pre-registered 2026-12-09 07:05 ET, before any run

Founder 2026-12-09: "so high atr small SL. so we want to front run the trade". The scalp as tested waits for the 1-minute CLOSE above
its levels, then buys the next ask — by then the entry is far from any tight stop. Front-run = a resting buy stop AT the level, filled
inside the minute, before the close confirms it.
Level (known at the close of the bar before): L = max(EMA20 + 1.0 × ATR14(1m), VWAP(18:00) + 1 SD). Armed for the next minute only when
that bar closed BELOW L and above the EMA 20, 09:30–10:00 ET. Entry: the first trade at or above L in the minute; fill = that trade's
price + 1 tick. Every trigger on its own. Tape NQ.c.0 2023-03 → 2026-03 (…/open_ticks). Stops honest (the triggering trade's price),
fee 0.288 pt, out at 30 minutes at the bid.
High ATR: ATR14(1m) of the bar before ÷ the median of the same minute's ATR over the 20 sessions before ≥ 1.2. Low = the rest.
Grid (printed whole): stop 0.25 / 0.5 / 0.75 / 1.0 × ATR · target 1.5 / 3.0 × ATR · high-ATR, low-ATR, all.

Judged: ONE cell — high ATR, stop 0.5 × ATR, target 3.0 × ATR. PASS only if its mean is above zero with t ≥ 2.5 on daily sums AND
both halves of the sample (split at the middle trading day) are above zero. Everything else is a description.
Also printed: the confirmed entry (close, next ask) on the days and minutes where both exist, same stop and target, for the paired gain
of being early; how often the breakout price is crossed and the bar still closes back below L (the cost of not waiting).
Program research/programs/open_scalp_front_run.py → out/open_scalp_front_run.txt.
