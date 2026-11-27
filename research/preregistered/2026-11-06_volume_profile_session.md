# 2026-11-06 — How the volume profile moves the session (written before the run)

Founder: "what about how the volume profile moves the session" → "on what ever data we have". Read-only;
research/programs/vp_session.py. Data: NQ and ES 1-minute bars with volume (data/edge_lab/cache/{NQ,ES}.csv, ET wall clock,
2010-07 → 2026-10-16); the day's ATR14 (NQ: nq_atr_edge_lab.csv; ES: 14-session mean RTH range from the bars). Eras 2010-18 / 2019-22 /
2023-26; ES is the second market.

NOT repeated (closed): the profile as an entry trigger — value-area break, the 80 % rule (2026-11-01_value_area.md), auction-theory
responsive / initiative / composite 80 % (2026-11-03_auction_theory.md), VWAP SD bands at POC / VAH / VAL (2026-11-03_vwap_sd_vp.md).
This study asks how the profile shapes the SESSION — descriptively, plus two decisive questions.

## Profile
RTH 09:30-15:59; each 1-minute bar's volume spread evenly over the ticks from its low to its high. POC = the tick with the most volume;
value area = the 70 % of volume grown outward from the POC (VAL-VAH). "Prior" = the previous FULL session (last bar ≥ 15:30).

## V1 Magnet (descriptive, with a clean control)
P(today's RTH session trades through the prior POC) vs P(it trades through the MIRROR level — the same distance from today's open on
the other side). Also the median minutes to the first touch. Per era and market. "Magnet" = POC touched more often than the mirror in
all three eras on both markets (sign test per era, reported; no decision).

## V2 Open location (descriptive)
Open above prior VAH / inside / below prior VAL → P(close > open), mean (close − open) ÷ ATR, P(trend day: |close − open| ÷ range ≥ 0.55),
P(the session revisits the prior POC). Per era, both markets.

## V3 POC migration (decisive)
At 11:00: M = (POC of 09:30-10:59 − the 09:30 open) ÷ ATR. Target: the 11:00 → 15:55 return ÷ ATR. Control: price momentum
P = (11:00 price − 09:30 open) ÷ ATR. Question: does M predict the afternoon BEYOND P? Regression afternoon ~ P + M (OLS, days as units,
HC1 errors) per era and market.
PASS: the M coefficient has the same sign in all three eras on NQ, |t| ≥ 2.5 in 2019-26 on NQ (Bonferroni over V3 + V4 at 0.05 →
two-sided 0.025 ≈ |t| 2.24; 2.5 used for safety), and the same sign on ES 2019-26.
## V4 Profile shape (decisive)
At 11:00: SHAPE = (POC of 09:30-10:59 − the 09:30-10:59 mid-range) ÷ that range (+ = volume piled at the top, P-shape; − = b-shape).
Same regression afternoon ~ P + SHAPE, same PASS rule.
A pass → candidate for a pre-registered strategy test (direction of the afternoon given the morning profile); nothing changes now.

## Results
(appended after the run)
Run 2026-11-06 as written (research/programs/vp_session.py → out/vp_session.txt; NQ 3,848 / ES 3,869 sessions).
- V1 magnet: barely. NQ prior POC touched 55 / 55 / 54 % vs its mirror 54 / 50 / 51 % (z +0.8 / +1.9 / +1.4); ES 51 / 50 / 55 % vs
  52 / 47 / 50 % (z −0.5 / +1.7 / +2.2). A small pull since 2019 (+3-5 points), none in 2010-18; median distance 0.35-0.42 ATR.
- V2 open location: opening INSIDE prior value → the POC is revisited 75-81 % (vs 36-46 % from outside — mostly the shorter distance).
  Open ABOVE VAH does not follow through: mean close − open +0.004 / −0.018 / −0.057 ATR (NQ), +0.026 / −0.024 / −0.062 (ES); open
  BELOW VAL drifts up (+0.03 to +0.08 ATR, up 55-59 %). The sessions lean back toward value (the same side as the 2026-11-01 finding
  that fading a value-area break beats following it) — small, descriptive, not a strategy.
- V3 POC migration by 11:00 → afternoon: **FAIL** (NQ t −0.4 / +0.0 / −0.5; 2019-26 t −0.3; ES −0.5).
- V4 morning profile shape (P / b) → afternoon: **FAIL** (NQ t −0.9 / −0.2 / −0.4; 2019-26 −0.4; ES −1.1). Price momentum by 11:00 does
  not predict the afternoon either (t ≤ 0.9).
Reading: the profile describes where the session traded; it does not tell where the rest of the session goes.

## Exact-data check (added 2026-11-06 after the founder asked how the profile was built — written before this check ran)
The study above APPROXIMATES the profile from 1-minute bars (each bar's volume spread evenly over its high-low ticks). Exact
volume-at-price exists for NQ 2023-03 → 2026-03 (Databento MBO, /home/theone/Desktop/bot/data/raw/mbo, every trade's price and size;
build/dbn_tool ticks). research/programs/vp_exact_check.py: (1) per session, exact vs approximate POC / VAL / VAH, difference in ticks
and in ATR (median, 90th percentile), days where the two sources disagree on the session's high / low by > 4 ticks excluded and counted
(contract-roll mismatches); (2) V1-V4 re-run on those sessions with exact profiles next to the approximation. Reading: if the exact
verdicts match the approximate ones, the 2010-26 conclusions stand; if not, they are withdrawn and redone on exact data only.
Exact-data check run 2026-11-06 (research/programs/vp_exact_check.py → out/vp_exact_check.txt; 38 MBO months, 743 sessions, 0 excluded).
- Accuracy of the bar approximation: VAL / VAH within 4 ticks at the median (0.5 % of the session range; p90 7-8 %) — good. The POC is
  within 11 ticks at the median (1.3 %) but p90 213 ticks (19 % of the range): on roughly 1 day in 10 the approximation picks the wrong
  one of two volume peaks. Morning POC: median 15, p90 242 ticks.
- Verdicts on exact profiles (same 742 sessions): V1 POC 56 % vs mirror 51 % (approx 56 / 52) — same; V2 above VAH −0.065, inside
  +0.037, below VAL +0.054 ATR (approx −0.074 / +0.057 / +0.044) — same; V3 M t +0.52 (approx −0.85) and V4 SHAPE t +0.93 (approx −1.13)
  — signs differ, both insignificant either way. **The conclusions stand**: value-area results are robust to the approximation; the
  POC-based ones carry ~10 % bad days but no verdict changes.
