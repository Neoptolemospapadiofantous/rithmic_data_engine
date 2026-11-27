# Pre-registration — "all flags" in the 10:00 direction, stop after 2 winners (written 2026-11-10, BEFORE any run)

Founder (with the /flags/research "all flags" checkbox): "so the gap and direction is set after 10:00 — what about the All flags
strategy, possibly 2 winners". Program: research/programs/allflags_after10.py → out/allflags_after10.txt. Rules below are fixed
before the first run; results are appended under "Results" as dated addenda only.

## Data
1-minute NQ and ES bars, data/edge_lab/cache/{NQ,ES}.csv (bar START, New-York wall clock), 2010-07 → 2026-11. RTH = 09:30-15:59 bars.
ATR = mean of the prior 14 sessions' RTH high − low (known before the open). Prior close = close of the prior RTH session's 15:59 bar.

## Direction, set at the 10:00 candle close (bars ≤ 09:59 only)
From preregistered/2026-10-18_path_direction_map.md (the confirmed pd_gap_1000 cell):
- gap = 09:30 open − prior close; gap side G = sign(gap) when |gap| ≥ 0.1 ATR, else no direction.
- path eff = |px − open| / max(hod − lod, 1) with px = the 09:59 bar close, hod/lod over 09:30-09:59.
- **D0** = G (no path gate) — comparison only.
- **D1** = G and eff ≥ 0.55 and px on G's side of the open (pd_gap_1000's gate).
- **D2** = D1 and the 45-minute 1m momentum side agrees: er = |c_t − c_{t−45}| / Σ|Δc| over the last 45 1m bars (all hours) ≥ 0.3,
  side = sign(c_t − c_{t−45}) = G, px on that side of the 09:30-09:59 VWAP and of the open.
No direction → no trades that day. (The roll-window exclusion of the original rule is not applied; the NQ.c.0 cache has no RTH bars on
quarterly expiry Fridays, so those days are simply absent.)

## Flags — the "all flags" recall tier, ported line by line from bot/frontend/src/lib/flags.ts `detectAll`
Chart bars aggregated from the RTH 1m bars aligned to 09:30; short side = mirrored bars. For each closed chart bar q (minute since 09:30
+ tf ≥ 10), F = 1..12: top h = q − F, pole low = lowest low of bars [h−30, h−2], the top must be the highest high since the pole start,
pole M = H − L ≥ 1.5 × the session's average chart-bar range so far and ≥ 0.05 ATR; pause bars h+1..q: highs ≤ H + 0.1 M, closes
≥ H − 0.6 M, pullback (H − pause low)/M in [0.02, 0.70], pause range ≤ 0.8 M; one open flag per pole start; one new flag per bar (first F).
Then followed on the 1m bars after bar q closes: a 1m high above the pause high (top) = break → entry stop order top + 1 tick (fill =
max(entry, that bar's open)); stop = the lowest low since the pause began, minus 1 tick (detectAll's own definition: `flagLow − 0.25`,
flagLow updated on every 1m bar before the break); a chart-bar close under H − 0.5 M = failed; 12 chart bars (incl. F) = expired.
Differences from the page, stated: `known` = none (the page's checkbox shows the researched tier and the recall tier together; here every
pole-and-pause is one list, so a researched-tier flag is included once); the page's registration window is replaced by the entry
windows below.
Charts: **1m = primary** (the founder trades 1m); 3m reported separately.

## Trade
Only flags on the day's direction side whose break bar starts at or after 10:00 and before the window end: **W1 10:00-11:30**
(founder's hours, primary) and W2 10:00-15:30. Target = entry + 2 × pole (arm F's 2.0 × pole). Same-bar stop and target = stop.
Flat at the 15:54 bar close (or the last RTH bar). One position at a time (a flag breaking while in a trade is skipped).
Cost $5 per contract round turn: NQ 0.25 pt, ES 0.10 pt. $ per 1 NQ (20 $/pt) / 1 ES (50 $/pt). R = net pts / (entry − stop).

## Daily caps (each variant)
- **C2W stop after 2 winners (founder)**, C1W stop after 1 winner, C2T at most 2 trades, NONE no cap.
- Every variant also stops for the day once the day's cumulative net R ≤ −3 (three losers).
Winner = net $ > 0.

## Primary test (the founder's idea) — the only one the PASS rules decide
**D1 · 1m · W1 10:00-11:30 · C2W · target 2 × pole.**
All other cells (D0/D1/D2 × 1m/3m × W1/W2 × 4 caps = 48 cells) are DESCRIPTION; a cell other than the primary would need its own new
pre-registration before it could count. Number of cells reported: 48 (+ the random controls).

## Controls
- **Random entry**: same days, same direction, same number of entries per day as the flag variant took, at random 1m bar closes between
  10:00 and the window end, each with the stop and target DISTANCES of the flag trade it replaces, one position at a time, same caps;
  200 seeds.
- Look-ahead checks: every entry ≥ 10:00 (asserted); direction uses bars ≤ 09:59 only; opposite-direction run (flags against D1)
  reported — it should be worse. A t > 10 means a bug.

## PASS (primary, all must hold)
1. net R/trade > 0 and net $/yr > 0 in NQ 2010-19, 2020-26 and 2025-26;
2. t ≥ 3 on per-trade $ in 2010-19;
3. beats the random-entry control in each period: net $/trade above the control's 90th percentile (200 seeds);
4. ES 2010-26 net ≥ 0.
To ADD to or REPLACE arm F (research/programs/out/flags_abkcfg_trades.csv, 1 NQ at $5): the combined book (both run, independent
positions) must add net $/yr in every period and its worst drawdown must not exceed 1.25 × arm F's alone (per period).

## Results
(appended after the run — rules above unchanged)

### Run 2026-11-10 (research/programs/allflags_after10.py → out/allflags_after10.txt; rules above unchanged)
PRIMARY D1 · 1m · 10:00-11:30 · stop after 2 winners, 1 NQ at $5:
| period | trades/yr | win | R/trade | $/trade | $/yr | t | random control $/trade median / 90th pct | flags beat |
|---|---|---|---|---|---|---|---|---|
| 2010-19 | 82 | 20.0 % | +0.081 | +9.0 | +732 | 0.85 | +18.7 / +30.6 | 12 % of seeds |
| 2020-26 | 87 | 18.5 % | +0.154 | +99.3 | +8,681 | 1.78 | +96.3 / +148.0 | 54 % |
| 2025-26 | 105 | 14.9 % | −0.092 | +12.5 | +1,304 | 0.09 | −2.4 / +130.5 | 54 % |
| ES 2010-26 | 83 | 18.8 % | −0.111 | +3.0 | +251 | 0.21 | +1.8 / +16.0 | 55 % |
**FAIL** — rule 1 (2025-26 R < 0), rule 2 (t 0.85), rule 3 (does not beat random entries in the same direction in any period).
The 10:00 direction is real (the same flags AGAINST it: −0.30 R, t −2.8 in 2010-19 and 2020-26), but the flags add nothing over a
random entry on that side. "Stop after 2 winners" never binds (C2W = no cap: one position at a time leaves < 2 winners by 11:30);
≤ 2 trades (C2T) is the best cap in every period (2020-26 +$9.5k/yr, 2025-26 +$7.4k) — description only. D0 (gap side, no path gate):
1m loses (2010-26 ES and 2025-26 NQ negative). D1/D2 on 3m look stronger in 2020-26 (+0.5-0.9 R) but are 2 of 48 cells, 2025-26
R < 0 for D1 3m, no control run — not evidence; would need their own pre-registration. Combined with arm F (independent positions):
+$0.7k / +$8.7k / +$1.3k a year on top, DD ×1.48 / ×1.06 / ×1.52 — fails the ≤ 1.25 × DD bar in 2010-19 and 2025-26 as well.
