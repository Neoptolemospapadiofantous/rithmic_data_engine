# 2026-11-01 — AI Pathways video "Claude tested 100,000 price action strategies" (z97PnFIPoFg, 2026-10-28): the one setup it says survived

Transcript: research/programs/inputs_20261101/aipathways_price_action_z97PnFIPoFg.txt. Written BEFORE the run.
The video (~5 yrs of 1m NQ + ES, 2 locked years) claims: 1-minute price action fails (costs eat 40 %, 9 % of versions profitable);
4-hour charts 45 % profitable; the ONE setup that passed on both markets: **4-hour change of character (CHoCH) — first 4h close through
the last higher low (lower high) after an up (down) trend, enter at that close, stop past the last swing, target 1R, hard stop,
NO sweep required, New York session only (08:00–16:00 ET), skip trades in the direction of a 3-day run** — "about $62,000 on one NQ
and $39,000 on ES over the two locked years", 39 of 48 versions profitable. Also: flip zones hold 11.5 pp more than random lines on the
first retest; confirmation beats buying the level; close-based stops lose; more touches do not strengthen a level.

## Test (research/programs/choch_4h.py, read-only on data/edge_lab/cache/{NQ,ES}.csv, 2010-07 → 2026-10)
4h bars from the 1m cache, two anchors (18:00 ET and 00:00 ET — his is unstated; at 18:00 only the 10:00 and 14:00 closes are
inside 08:00–16:00, at 00:00 the 08:00 / 12:00 / 16:00 closes). Swings = fractal highs/lows with n ∈ {2, 3} bars each side, confirmed
n bars later. Trend = last two confirmed swing highs AND lows both rising (up) / both falling (down). CHoCH = in an up trend a 4h close
below the last confirmed higher low → SHORT at the next 4h open; mirror for longs. Stop = 1 tick past the last confirmed swing high
(low); target rr ∈ {1, 2} × risk; exits resolved on the 1m bars (stop before target inside a minute); hold until exit, no time cap
(his spec). Variants: ny ∈ {0, 1} (signal bar must CLOSE inside 08:00–16:00 ET), run3 ∈ {0, 1} (skip when the trade's direction equals
the sign of the last three RTH closes' move). Grid 2 × 2 × 2 × 2 × 2 = 32 cells per market; ALL are reported, none is picked.
Cost 1.5 pts × (ATR14 / today's ATR14) per round trip on NQ, 0.5 on ES (scaled the same way). Also reported: his locked window
(2024-10 → 2026-10 is the newest two years here) in $ per contract, and 2025-26 separately.
Controls (200 seeds): random-direction twin (same entries, coin-flip side) and random-entry twin (same trade count, random 4h bars,
same stop distance in ATR, same rr). **PASS** = the video's exact cell (rr 1, ny 1, run3 1) with n = 2 or 3 has mean net > 0, t ≥ 2.0
over 2010-24 on BOTH NQ and ES at BOTH anchors, 2025-26 > 0 on NQ, and beats both controls ≥ 95 %. Anything else FAIL; the grid tells
which claims (NY filter, run filter, 1R) help. A secondary read: the same program at 1h bars (his "higher charts work better").

## Results (scratchpad choch/{nq,es}_4h.txt; first run voided — the 4h bar builder produced one bar a day, fixed before any reading)
**FAIL.** The video's exact cell (4h CHoCH, 1R, hard stop, no sweep, NY-session close, skip 3-day-run direction), 2010-24:
| market | anchor | n | trades | win | net/trade | t | 2010-18 / 2019-24 / 2025-26 | locked 2 y ($/contract) | > flip | > random |
|---|---|---|---|---|---|---|---|---|---|---|
| NQ | 18:00 | 2 | 218 | 51 % | +8.8 pts | 0.85 | +11 / +16 / **−41** | −8,165 | 86 % | 75 % |
| NQ | 18:00 | 3 | 216 | 53 % | +9.2 | 0.94 | +10 / +25 / −66 | −21,496 | 82 % | 80 % |
| NQ | 00:00 | 2 | 276 | 47 % | −13.2 | −0.85 | +9 / −42 / −18 | −19,360 | 22 % | 38 % |
| NQ | 00:00 | 3 | 259 | 53 % | +23.5 | 1.30 | +7 / +39 / +54 | +21,344 | 89 % | 90 % |
| ES | both | 2-3 | 188-262 | 46-53 % | −1.6 … +5.4 | 0.1-1.1 | ≈ 0, 2025-26 mostly negative | −24k … +4k | 57-88 % | 52-90 % |
No cell in the 32 × 2 grid reaches t ≥ 2 on NQ; the best (18:00, n 2, 2R, NY, no run filter) is t 2.24 with 2025-26 −100 pts/trade.
His "$62,000 on one NQ / $39,000 on ES in the two locked years" does not reproduce: our newest two years give −$8k to +$21k on NQ
(one anchor/n combination of four is positive) and −$24k to +$4k on ES. ~15 trades a year, average hold 20-25 four-hour bars (4-5 days):
these are swing trades, illegal on a flat-by-close prop account regardless. What the grid does say: the NY-close filter helps on NQ
(+9 vs −11 without it at 18:00), the 3-day-run filter does little, 2R beats 1R in-sample but not out of sample, and the 4h structure
reversal on NQ was a 2019-24 pattern that has been losing since 2025. The 1h grid is the secondary read below.
**1h secondary read:** NQ exact cell +4.7 pts/trade (n 2, 617 trades, t 0.38; 2010-24 ≈ 0, 2025-26 +37 on ~40 trades) / +0.7 (n 3); ES
−1.4 / −0.5. Nothing. The 2025-26 NQ figure is one good year on a rule that did nothing for fourteen — not evidence.
