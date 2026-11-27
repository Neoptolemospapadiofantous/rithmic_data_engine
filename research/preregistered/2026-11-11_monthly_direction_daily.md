# Monthly direction → one trade a day in it, with and without stop-and-reverse (pre-registered 2026-11-11, before any run)

Founder: "so lets say on the monthly we have a direction short we should be doing this once a day sell and reverse."

## Known before
mac_trend200 (SMA200 regime + yesterday's move, green-day bracket) lost −1.1 pts/trade (2026-11-11). NQ drifts up over time, so a
"monthly direction" rule must beat ALWAYS LONG, not only a coin.

## Monthly direction (known before the open; daily closes, RTH)
MD1 last 20 sessions' move ≥ 1 ATR → its sign · MD2 same, ≥ 2 ATR · MD3 20-session move ≥ 1 ATR AND straight (e20 ≥ 0.3) ·
MD4 the open beyond the prior calendar month's high (long) / low (short).
## Daily trade (1 NQ, $5 = 0.25 pt, entry at the 09:30 open, flat 15:54 close)
B1 green-day bracket stop 0.30 ATR / target 0.10 ATR · B2 1:1 at 0.10 ATR · B3 hold to the close, stop 0.30 ATR.
SAR: if the first trade is STOPPED, open one trade the other way at the stop price with the same bracket (once a day).
4 × 3 × 2 = 24 cells. Program research/programs/monthly_direction_daily.py → out/monthly_direction_daily.txt (2010-07 → 2026-11).

## Controls per cell (same days, same brackets)
coin side (200 seeds) and ALWAYS LONG. Reported separately: the SHORT-direction days alone.
## Verdict (fixed now)
A cell PASSES if 2011-26 $/day > 0 with t ≥ 2, beats the coin p95 AND always-long, 2011-19 and 2020-26 both > 0. 24 cells → a lone
pass with t < 2.9 is a candidate only. Green-day % reported for every cell.

## Result 2026-11-11 (after the run; rules unchanged) — 0 of 24 cells pass (out/monthly_direction_daily.txt)
No cell beats ALWAYS LONG on the same days, and none reaches t 2. The SHORT side (down-month days) loses in 23 of 24 cells: e.g. MD1
(20-session move ≥ 1 ATR) shorts −$26/day (green bracket), −$81 (hold), MD4 (open below the prior month's low) shorts −$33 / −$192;
the one positive short cell (MD3 1:1 +SAR +$32, 244 days) is noise among 24. Best overall cells are long-heavy holds (MD3 hold +SAR
+$88/day, t 1.56) and still trail always-long (+$180). Stop-and-reverse lifts the hold cells (the reversal captures the day's real
move) but never above always long. Green-day brackets give 73-74 % green days and lose money (−$10 to −$23/day) except MD3.
Reading: NQ intraday does not continue the monthly direction; down months tend to bounce intraday, and the long drift dominates.
