# 2026-11-08 — Level to level: pullback / bounce at a key area, target the NEXT key area (written before the run)

Founder, after today's six fails: "we dont want any breakout trades only pullback to key areas and go. Pullback or bounce from one key area
to another". What was wrong with today's tests, in their terms: fixed R targets (1-2R) instead of the next level, and tiny stops. Earlier
level work (2026-11-03 level map: symmetric ±0.1/0.2 ATR barriers, 60-bar exit) never targeted the next level either. NEW: entry on a
bounce off a key area, exit AT the next key area in the trade's direction, stop just beyond the touched area, never a breakout.
Program research/programs/level_to_level.py, read-only. NQ decides 2010-07 → 2026-11-05, ES confirms. Sessions NY (09:35-14:30 signals,
flat 15:55), LONDON (02:00-08:29, flat 09:29), ASIA (18:00-00:59, flat 01:59), each judged alone.

## Key areas
Prior full RTH session: POC, VAH, VAL (70 % value area, profile as in today's files), high, low. NY also: overnight (18:00-09:29) high
and low. Dynamic: session VWAP, ± 1 SD, ± 2 SD (anchored at the session start, read at the previous 1m close, from minute 15 on).

## Rule
TOUCH (support, long): a 1m bar trades ≤ L − 1 tick while price was above it — the highest high of the previous 15 bars ≥ L + 0.10 ATR
and the previous close > L (resistance/short mirror). Never a trade through the level.
TARGET = the nearest OTHER key area beyond entry in the trade direction (at least 0.05 ATR away). STOP = L ∓ 0.10 ATR (beyond the
touched area). Trade only if target distance ≥ stop distance (reward ≥ risk); no target in reach → no trade.
Entries: E1 LIMIT — filled at L on the touch bar (stop checked on that same bar first: if its low also reaches the stop, it is a loss).
E2 CONFIRM — the first 1m close back on the bounce side within 5 bars of the touch, enter at the next open (stop/target re-measured from
that price; skipped if the stop traded first or reward < risk).
Filter: F0 any bounce · F1 PULLBACK only — trade only in the direction of price vs session VWAP at the touch (long when the bar 15 min
earlier closed above VWAP, short when below), so a long is a dip into a level in an up-session, and the VWAP itself can be the level.
Cells per session: {E1, E2} × {F0, F1} = 4 → Bonferroni p ≤ 0.0125. One position at a time, ≤ 3 trades per session, flat at session end.

## Cost, control, bar
Cost as today (NQ 1.36 + 0.5 on stops; ES 0.5 + 0.25). Control: every static level shifted ± 0.25 ATR and every VWAP band ± 0.5 SD
(same code, same days), paired per session, within-year sign permutation. Bar: net R/trade > 0 in 2010-18, 2019-22 AND 2023-26; t ≥ 3;
PF ≥ 1.2; ≥ 20 trades/year; control p ≤ 0.0125; ES 2019-26 > 0. Also printed: win rate, average win/loss in points, the level types that
are touched / targeted most, and the latest NQ trades (full list in out/level_to_level_trades.csv).

## Results
(appended after the run)

### Run 2026-11-08 (out/level_to_level_{ny,london,asia}.txt, trades out/level_to_level_trades_{ny,london,asia}.csv). **All 12 cells FAIL.**
NQ net R/trade (E1F0 / E1F1 / E2F0 / E2F1): NY −0.29 / −0.31 / −0.25 / −0.25 (478-621/yr) · LONDON −0.31 / −0.30 / −0.20 / −0.22 ·
ASIA −0.22 / −0.21 / −0.20 / −0.18. Win 39-46 %; at today's size avg win +49 … +67 pts, avg loss −57 … −72. ES the same or worse.
Control: NY E1F0 real levels beat shifted ones by +0.15 R per session (p 0.0003) — the levels carry information there, but not enough to pay;
every other cell real ≈ fake. By level (NY E1F0 shown in the file): PD VAL is the least bad in London/Asia (−0.11 … −0.21 R, win 46-48 %).

## Addendum before the next run (founder: "obviously each level needs to have a high volume node")
Same rule, cost, sessions, control, bar; only the level set changes. HVN strength of a price = the prior full RTH session's volume profile
(1m volume over each bar's ticks), smoothed ± 4 ticks, at that price ÷ its maximum (0 outside the profile).
H1 KEY AREAS AT AN HVN: the key areas above, kept only while their strength ≥ 0.60 (VWAP bands checked minute by minute).
H2 HVN PEAKS: the profile's local maxima of the smoothed volume with strength ≥ 0.60, at least 0.10 ATR apart (the POC is always one).
Cells per session: {H1, H2} × {E1, E2}, F0 only (F1 never helped) = 4 → Bonferroni p ≤ 0.0125. Control: the qualifying levels shifted
± 0.25 ATR (VWAP bands ± 0.5 SD) — does the exact high-volume price matter?

### HVN run 2026-11-08 (HVN=1 → out/level_to_level_hvn_{ny,london,asia}.txt, trades out/level_to_level_hvn_trades_*.csv). **All 12 cells FAIL.**
NQ net R/trade (E1H1 / E1H2 / E2H1 / E2H2): NY −0.31 / −0.32 / −0.25 / −0.23 (112-154/yr) · LONDON −0.32 / −0.29 / −0.23 / −0.15 ·
ASIA −0.29 / −0.11 / −0.19 / −0.08 (18-30/yr). Win 28-41 %, avg win +62 … +106 pts vs loss −55 … −73 at today's size. ES negative in all.
The HVN filter makes the KEY AREAS matter more (NY real − fake +0.12 / +0.09 R per session, p < 0.0001; London p 0.003) but not enough
to pay; HVN PEAKS themselves are no better than shifted prices (p 0.30-0.95). Best rows: ASIA E2H2 −0.08 R (2019-22 +0.06), NY E2H1 VWAP
touches +0.01 R on 206. Not adopted.

## Addendum 2 before the next run (founder: "fix the node definition and test it")
Why: the ± 4-tick smoothing made a node a single spike — on most days only the POC qualified (11-04: VAL/VAH strength 0.37, 10-27:
0.16 / 0.01), so there was rarely a next level to target (2025: 97 trades vs 617 unfiltered). WIDE NODE: volume summed over a band
0.05 ATR wide centred on each tick (≈ 24 NQ pts at ATR 479), ÷ the busiest band; a level is at a node when ≥ 0.50; peaks = local maxima
of that banded volume ≥ 0.50, at least 0.10 ATR apart (POC always). Everything else identical (H1/H2 × E1/E2, control, bar, Bonferroni
p ≤ 0.0125 per session). Files out/level_to_level_hvnw_*.txt / _trades_*.csv.

### Wide-node run 2026-11-08 (HVN=wide → out/level_to_level_hvnw_*.txt, trades _hvnw_trades_*.csv). **All 12 cells FAIL.**
NQ net R/trade (E1H1 / E1H2 / E2H1 / E2H2): NY −0.27 / −0.36 / −0.23 / −0.27 (145-223/yr) · LONDON −0.37 / −0.31 / −0.26 / −0.20 ·
ASIA −0.24 / −0.17 / −0.21 / −0.10. ES negative in all. NY key areas at a wide node: real beats shifted levels clearly (+0.15 / +0.09 R
per session, p < 0.001) and the eras improve to −0.48 / −0.02 / +0.015 (limit) and −0.39 / −0.05 / +0.009 (confirm) — break-even since
2019, never positive enough; 2010-18 sinks it. Node peaks: real worse than shifted in NY (p 0.997-0.999). Not adopted.

## Addendum 3 before the next run (founder: "so we get nice winners. simply increase the WR")
Wide-node set (HVN=wide), E2 confirm entry, H1 and H2. Four win-rate levers, each a cell:
W1 stop 0.25 ATR beyond the level (outside the node band) · W2 stop 0.50 ATR · W3 no re-entry at a level once it stopped out that session
(stop 0.10 ATR) · W4 half off halfway to the target and the stop moves to entry (stop 0.10 ATR; cost as one position, stop slippage on
the part stopped). Reward ≥ risk is still required for W1-W2 (fewer trades — the next level must be farther than the wider stop).
Cells per session {H1, H2} × {W1..W4} = 8 → Bonferroni p ≤ 0.00625. Same control (shifted levels) and bar; win rate printed beside net R.
