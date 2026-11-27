# 2026-11-06 — Session pattern scan with built-in replication (written before the run)

Founder: "check and analyse each session and lets identify more patterns". Read-only; research/programs/session_patterns.py. NQ 1-minute
bars 2010-07 → 2026-11-05 (ES confirms the survivors), sessions ASIA 18:00-01:59 · LONDON 02:00-09:29 · NY OPEN 09:30-10:59 · MIDDAY
11:00-13:59 · CLOSE 14:00-15:59, ATR = edge_lab ATR (inputs_20261106), VIX = CBOE closes before the session.

## Features (known before the session starts)
PREV session (ASIA ← prior RTH day, LONDON ← ASIA, NY OPEN ← LONDON, MIDDAY ← NY OPEN, CLOSE ← MIDDAY): F1 return ÷ ATR, F2 range ÷ ATR,
F3 efficiency (|close − open| ÷ range), F4 close location in its range, F5 volume ÷ its 20-session mean. F6 overnight return (ASIA +
LONDON) ÷ ATR [for NY OPEN / MIDDAY / CLOSE only]. F7 gap (09:30 open − prior RTH close) ÷ ATR [NY sessions only]. F8 VIX level, F9 VIX
5-session change. F10 weekday Monday vs Friday vs mid-week (Tue-Thu as the reference: two contrasts). F11 prior RTH day close location
(IBS). F12 prior RTH day return ÷ ATR. F13 5-day return ÷ ATR.
## Targets (per session)
T1 return ÷ ATR (direction), T2 range ÷ ATR (size), T3 trend (efficiency ≥ 0.55).
## Test
Per feature × session × target: top tercile vs bottom tercile of the feature (cut points from 2010-18; weekday: the contrast itself),
mean difference with a Welch t. Discovery 2010-18: Benjamini-Hochberg FDR q 0.05 over all tests. REPLICATED = FDR-significant in
discovery AND the same sign with p ≤ 0.05 in 2019-22 AND in 2023-26. Directional (T1) survivors: the effect in points at today's ATR
(307) vs one round-trip cost (1.36 pts) — "tradeable-sized" only if ≥ 2 × cost — and checked on ES (same sign 2019-26).
Size (T2) survivors are volatility clustering — useful for sizing, not direction; reported as such.
Nothing changes in any book; a replicated directional pattern becomes a candidate for its own pre-registered strategy test.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/session_patterns.py → out/session_patterns.txt). 198 tests; 60 FDR-significant in 2010-18; **42
REPLICATED — every one a SIZE (range) pattern. DIRECTION: 0 replicated (only one direction test was even FDR-significant in 2010-18 —
London after a trending Asia, −0.048 ATR — and it vanished: −0.026 p 0.35, +0.004 p 0.89). TREND vs chop: 0 replicated.**
What does replicate, in every session and all three eras (top − bottom tercile, session range in ATR):
- bigger previous-session range or volume → bigger session (+0.10 to +0.30 ATR; the strongest, p down to 1e-63);
- VIX up over 5 days → bigger session (+0.11 to +0.22 ATR, every session);
- after DOWN moves — negative previous session / prior day / 5 days, a low close location — bigger sessions (−0.05 to −0.19 ATR for
  the up side): the down-market volatility asymmetry;
- Monday Asia is bigger (+0.08 to +0.11, the weekend); the CLOSE session is smaller on Mondays and Fridays (−0.05 to −0.10).
Reading: the next session's SIZE is forecastable from what is known before it (volatility clustering); its DIRECTION and whether it
trends are not, in any session. Size forecasts are useful for sizing / stops / deciding when moves are big enough to beat cost — a
candidate for a pre-registered "trade only / size up when the forecast range is high" test on the existing strategies.
