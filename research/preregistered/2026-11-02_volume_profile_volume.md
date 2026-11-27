# 2026-11-02 — Volume profile × volume (founder: "and volume test with volume profile")

Written BEFORE the run. NQ 1m cache 2010-07 → 2026-10, day session, cost 1 pt per round trip, fit 2010-24 (eras 2010-18 / 2019-24),
holdout 2025-26. Script `research/programs/vp_volume.py` → `out/vp_volume.txt`.

**Volume profile definition (owned 1m OHLCV):** prior RTH session's volume distributed uniformly over each 1m bar's low-high range
into price bins of 0.02 × ATR-14 (≈ 6 pts today, ≈ 1 pt in 2011); POC = the heaviest bin; value area = the 70 % of volume grown
from the POC bin by the larger neighbour (standard); HVN / LVN = local maxima ≥ 1.5× / local minima ≤ 0.4× the mean bin volume
inside the value area, ≥ 4 bins from the POC. The DEVELOPING profile is the same construction over today's bars so far.
Bar relative volume (bRV) = the 5m bar's volume / the mean of the previous 20 five-minute bars of the same session (≥ 6 bars needed).

**Already in the ledger — NOT re-run:** VAH/VAL break with the DAY's relative volume (`va_break`), the 80 % rule (`va_80`), POC / VA /
naked-POC / developing-VA as wave-fade levels (vp_wave_search), levels as wave filters (wave_entries), developing-POC side as a VWAP-book
filter, LVN REJECTION (m4 scratch sim), naked-POC paper levels (`lv_*`). This set is the volume-CONFIRMATION side and the
continuation (acceptance) side those did not test.

| id | rule (5m closes 09:35-14:00 unless stated; stop 0.25 ATR, target 2R, flat 15:55, ≤ 2 trades/day) |
|---|---|
| V1 LVN traversal | the 5m bar closes THROUGH a prior-day LVN (opened on one side, closed on the other) with bRV ≥ 1.5 → continue; variant V1a without the volume condition |
| V2 volume-confirmed VA break | first 5m close beyond VAH / VAL; bRV ≥ 1.5 → break direction (V2b); bRV < 0.8 → FADE back into the area (V2f) |
| V3 POC migration | at the 11:00 close: today's developing POC above BOTH the first-hour POC and yesterday's POC and price above today's POC → long to 15:55 (mirror); no stop (day trade), reported in pts |
| V4 level test by volume | a 5m bar touches yesterday's POC / VAH / VAL (low ≤ level ≤ high) coming from one side; bRV < 0.7 → fade (trade back the way it came, V4r); bRV ≥ 1.5 and the close beyond the level → accept (V4a) |
| V5 composite break | V2 on the 5-day composite profile's VAH / VAL (bRV ≥ 1.5 break only) |
| V6 profile shape | share of yesterday's volume above its POC ≥ 0.60 → long 09:30 → 15:55 next day; ≤ 0.40 → short; no stop |

Candidate if ALL hold: t ≥ 2 over 2010-24 after cost, PF ≥ 1.2 (R-trades) or t ≥ 2 (day trades), both fit eras ≥ 0, 2025-26 same
sign, random-direction control ≥ 95 % (500 sign shuffles). 9 cells; one at t ≈ 2 is noise. A candidate goes to edge_lab (profile
features would need adding to the DSL) + readiness, then a paper twin.

## Results (appended after the run)
Run 2026-11-02 13:40 ET, as registered. Full table `research/programs/out/vp_volume.txt` (3,827 prior-day profiles).

| id | n fit | 2010-18 / 2019-24 / 2025-26 | t fit | PF | win | control |
|---|---|---|---|---|---|---|
| V1 LVN traversal, bRV ≥ 1.5 | 168 | −0.16 / +0.15 / −0.48 R | −0.5 | 0.91 | 40 % | 28 % |
| V1a LVN traversal, any volume | 739 | −0.17 / −0.03 / −0.09 R | −2.4 | 0.83 | 35 % | 1 % |
| V2b VA break, bRV ≥ 1.5 | 381 | −0.14 / −0.05 / +0.18 R | −1.8 | 0.82 | 40 % | 5 % |
| V2f VA break fade, bRV < 0.8 | 1,468 | −0.12 / +0.01 / +0.03 R | −2.0 | 0.89 | 38 % | 2 % |
| V4a level accept, bRV ≥ 1.5 | 610 | −0.05 / +0.02 / +0.13 R | −0.6 | 0.95 | 41 % | 26 % |
| V4r level reject, bRV < 0.7 | 1,473 | −0.12 / +0.03 / +0.13 R | −1.9 | 0.90 | 39 % | 3 % |
| V5 composite VA break, bRV ≥ 1.5 | 232 | −0.21 / −0.07 / +0.16 R | −2.2 | 0.73 | 35 % | 2 % |
| V3 POC migration 11:00 → 15:55 | 567 | −2.0 / +2.4 / +24.3 pts | −0.0 | 0.99 | 50 % | 48 % |
| V6 profile shape (volume above POC) | 2,399 | −1.2 / −2.0 / +29.4 pts | −0.8 | 0.95 | 47 % | 21 % |

**ALL NINE FAIL.** Bar volume neither confirms nor refutes a level: the high-volume break (V2b, V4a, V5) and the low-volume
rejection (V2f, V4r) both lose over 2010-24, LVNs are crossed as often as they hold, and the two day-direction reads (POC
migration, profile shape) are ≈ 0 in the fit period and positive only in 2025-26 — the year in which every long rule is positive
(long-every-day base rate 2025-26: +0.9 to +29 pts depending on the subset). Together with vp_wave_search, wave_entries, va_break /
va_80, the LVN scratch sim and the `lv_*` paper levels, the volume profile has now been tested as level, trigger, filter, target and
shape; nothing survives. Do not re-run with other bin widths or thresholds.
