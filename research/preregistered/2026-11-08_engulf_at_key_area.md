# 2026-11-08 — Engulfing candle after price tags a key area, traded as the reversal (written before the run)

Founder: "also test engulfing candle after a specific key area". Already dead (not re-run): engulfing anywhere (2026-10-16 `pat_engulf`
−0.84 pts; 2026-11-02 practitioner P4 t −16) and `pc_engulf_lvl` (2026-11-02: NY only, levels ph/pl/pc/onh/onl/VWAP/round, WITH the
trend, 1.5R → −4.2 pts, FAIL screen). NEW here: the prior-day VOLUME-PROFILE levels, the REVERSAL off the level (mean reversion), a
"price came to the level" requirement, and three sessions. Program research/programs/engulf_key_area.py, read-only. NQ decides
2010-07 → 2026-11-05, ES confirms. Profile, ATR, cost and fake-level control exactly as 2026-11-08_pd_va_failed_auction.md.

## Key areas (known before the session)
G1 PD VALUE: prior full RTH session's POC, VAH, VAL (70 % value area, 1m volume spread over each bar's range).
G2 PD EXTREMES: prior RTH high and low; in the NY session also the overnight (18:00-09:29) high and low.

## Rule (5m bars from the session start)
SUPPORT test of level L (long): price came from above (the 5m close 30 min earlier was > L + 0.10 ATR), a 5m bar's low reaches
≤ L + 0.03 ATR (the TAG), and within the tag bar or the next 2 bars a BULLISH ENGULFING bar prints (previous bar red, this bar green,
opens ≤ previous close, closes ≥ previous open) whose 2-bar low is within 0.15 ATR of L and whose close is above L → long at the next
1m open. Stop = the 2-bar low − 1 tick (minimum 0.05 ATR). Target 1.5R or 2R. RESISTANCE mirror (short). One position at a time, ≤ 2
trades per session per cell. Signals: NY 09:35-14:30 (flat 15:55), LONDON 02:00-08:29 (flat 09:29), ASIA 18:00-00:59 (flat 01:59).
Cells per session: {G1, G2} × {1.5R, 2R} = 4 → Bonferroni p ≤ 0.0125 within a session; each session judged on its own.

## Control — does the key area matter?
The same code with FAKE levels: G1 shifted ± 0.5 × the value-area width, G2 shifted ± 0.25 ATR. Paired per session (real − mean of
the two fakes, net R summed per session), within-year sign permutation, p ≤ 0.0125. Also printed: every engulfing bar in the window
with the same stop/target and no level (the pattern alone).

## Bar (fixed now)
PASS if: net R/trade > 0 in 2010-18, 2019-22 AND 2023-26; pooled t ≥ 3; PF ≥ 1.2; ≥ 20 trades/year; beats the fake-level control
(p ≤ 0.0125); ES same rule net R > 0 over 2019-26. A pass = a paper variant only.

## Results
(appended after the run)

### Run 2026-11-08 (research/programs/engulf_key_area.py, SESS=RTH|LONDON|ASIA → out/engulf_key_area_{rth,london,asia}.txt). **All 12 cells FAIL.**
NQ net R/trade (G1 1.5R / G1 2R / G2 1.5R / G2 2R): NY −0.26 / −0.27 / −0.24 / −0.26 (141-242/yr) · LONDON −0.38 / −0.41 / −0.35 / −0.34 ·
ASIA −0.37 / −0.45 / −0.39 / −0.42. Win 34-43 % = the break-even rate of the target (40 % at 1.5R, 33 % at 2R), so ≈ 0 before cost; the
cost is large in R because the stop under a 2-bar 5m low is small. Real vs fake levels p 0.07-0.94 (never better than shifted levels);
ES negative in every session. The engulfing pattern alone (no level): −0.22 / −0.46 / −0.48 R — at a key area it is no better than anywhere.
2023-26 is the only era near zero (−0.14 … +0.15). Not adopted.
