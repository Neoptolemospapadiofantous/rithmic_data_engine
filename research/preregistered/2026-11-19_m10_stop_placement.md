# 10:00 momentum — does a pullback entry pay through a TIGHTER STOP? (pre-registered 2026-11-19, before the run)
Founder, after 2026-11-19_m10_pullback_entry (0/12 in points with the same 0.15-ATR stop): "its not only the extra points but the SL
placement". Fair: that test fixed the stop distance, so a better entry could not buy a smaller stop and more contracts. Here every variant
risks the SAME DOLLARS: result = net R per SIGNAL DAY, R = that variant's own stop distance, cost 0.25 pt per contract charged in R
(0.25 / R), unfilled = 0. Program research/programs/m10_stop_placement.py → out/m10_stop_placement.txt. Signal, bars, fill rules and the
exit management are those of 2026-11-19_m10_pullback_entry (half off at +1 R, the rest's stop to the fill once +1 R traded, 15:54 close).
Limit orders are alive to 10:30. Structure stops sit 0.02 ATR beyond the level (previous minute's value); if that is closer than 0.03 ATR
to the fill (or on the wrong side) the stop is 0.03 ATR — the floor.

- B0 market 10:00, stop 0.15 ATR (base)
Stop size alone (market entry): - B1 market, 0.10 ATR · B2 market, 0.05 ATR
Structure stop, market entry:   - B3 market, stop beyond EMA 20 · B4 market, stop beyond the 09:30 VWAP
Pullback entry + tight fixed:   - B5 limit EMA 9, 0.10 ATR · B6 limit EMA 9, 0.05 ATR
Pullback entry + structure:     - B7 limit EMA 9, stop beyond EMA 20 · B8 limit EMA 9, stop beyond VWAP
                                - B9 limit EMA 9, stop beyond the extreme of the 5 minutes before the fill
                                - B10 limit EMA 20, stop beyond VWAP · B11 limit VWAP + 1 SD (trade's side), stop beyond VWAP
PASS: net R per signal day ≥ B0 in 2010-19, above B0 in 2020-24 AND 2025-26, paired day-by-day t ≥ 2 vs B0 over 2020-26.
Eleven looks: about half a false PASS by chance. Printed without a verdict: median stop in points (2020-26), share of days > 0, the
worst run of losing days, and the largest single day in R (a result carried by one day is not a result).
