# 2026-11-02 — resting entries just above / below VWAP and volume-profile levels (founder: "we place trades right below or above levels … test these")

Written BEFORE the run. The founder trades by placing the order a few ticks beyond a level. Earlier tests closed the level
as a trigger at the bar close (2026-11-02 vwap_sd_1to1, volume_profile_volume). This test is the founder's execution: a
RESTING LIMIT just on the trend side of the level, with the three conditions the data pointed to — trend side only, volatile
days, a stop past the level wide enough to survive a wick.

Data: NQ 1m cache (`data/edge_lab/cache/NQ.csv`, ends 2026-10-16), day session 09:30-16:00 ET. Fit 2010-24 (eras 2010-18 /
2019-24), holdout 2025-01 → 2026-10-16. Script `research/programs/level_entries.py` → `out/level_entries.txt`.

## Levels (all known before the bar that can fill — VWAP/SD from the PREVIOUS bar's close, prior-day levels from yesterday)
| id | long level (VWAP rising) | short level (VWAP falling) |
|---|---|---|
| VW | session VWAP | session VWAP |
| SD | VWAP + 1 SD (pullback to the upper band) | VWAP − 1 SD |
| PD | prior-day RTH high (retest after a break) | prior-day RTH low |
| VA | prior-day value-area high (70 % of RTH volume) | prior-day value-area low |

Trend side = VWAP now − VWAP 30 bars ago > 0 → longs only; < 0 → shorts only. A level is ARMED for a long once a bar closes
≥ level + 0.05 × ATR (price is above it); the order then rests at entry = level + 2 ticks (0.5 pt). Fill only if a later bar's
low trades THROUGH the entry (low ≤ entry − 0.25) — touch-only is not a fill. Mirror for shorts. Entries 09:45-15:00 ET,
≤ 2 a day, one position at a time, a filled level is not re-used that day.

Stop = level − k × ATR (k ∈ {0.05, 0.10, 0.20}); ATR = 14-session average of RTH high − low, known at the open.
Exit ∈ {2R target, hold to the 15:55 close}. Stop first when a bar covers both.

Day filter ∈ {all days, VOL = prior VIX close ≥ 20}.

Cost (today's measured cost, scaled to each day): 1.4 pts per round trip at today's ATR (≈ 0.0035 ATR) + 0.75 pt (3 ticks)
on stop exits, each × that day's ATR ÷ today's (~400 pts). Results in R (net ÷ stop distance) and in ATR.

4 levels × 3 stops × 2 exits × 2 filters = 48 reads.

## Bar (fixed now)
Candidate only if ALL hold on 2010-24: t ≥ 3.0 (48 reads), PF ≥ 1.2, mean > 0 in both eras, ≥ 30 trades/yr (all days) or
≥ 10/yr (VOL), holdout 2025-26 mean > 0, random-direction control ≥ 95 % (same fills, opposite side with mirrored stop/target
on the same bars, 1 draw per trade × 400 sign draws). A candidate goes to edge_lab + readiness, never straight to live. The
main read is the founder's hypothesis: VOL filter on, any level, k 0.10.

## Results (appended after the run)
Run 2026-11-02 after the registration, as written (3,720 sessions 2010-07-22 → 2026-10-15). Full table `research/programs/out/level_entries.txt`.

**No candidate. 0 of 48 reads pass; none reaches t ≥ 2 on 2010-24.**

| read | n/yr | win % | R/trade 2010-24 | t | holdout R |
|---|---|---|---|---|---|
| founder's main read: VOL, k 0.10, 2R — VWAP / SD / PD / VA | 96 / 97 / 28 / 30 | 32-34 | −0.08 / −0.03 / −0.04 / −0.03 | −2.1 … −0.4 | −0.12 / +0.03 / −0.15 / +0.28 |
| best t in the grid: VA, VOL, k 0.10, hold | 30 | 19.5 | +0.07 | +0.56 | −0.02 |
| tightest stop (k 0.05), any level, 2R | 28-349 | 30-36 | −0.19 … 0.00 | −9.6 … +0.1 | negative |

What it says: a stop just past the level (0.05 ATR ≈ 20 pts today) is run through ~70 % of the time — worst result in every level.
Widening it to 0.20 ATR brings every level to about zero, never above. The VIX ≥ 20 filter helps a little at every level
(the volatility bet again) but not to a positive edge. Trend side beats the opposite side at tight stops (control 98-100 %) —
both lose, the opposite loses more: price usually does bounce off the level, just not by enough to pay a 2R trade after cost.
Levels are closed as resting-limit entries too (adds to vwap_sd_1to1 and volume_profile_volume, same day).
