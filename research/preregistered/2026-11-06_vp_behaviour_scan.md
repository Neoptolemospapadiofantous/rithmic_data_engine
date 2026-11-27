# 2026-11-06 — Volume-profile behaviour scan per session, with built-in replication (written before the run)

Founder: "test all. also test the volume profile POC VAH VOL style of behavior as well as all of these". Read-only;
research/programs/vp_behaviour_scan.py. Same framework as 2026-11-06_session_patterns.md: NQ (decides) and ES (confirms) 1-minute bars
2010-07 → 2026-11-05, sessions ASIA 18:00-01:59 · LONDON 02:00-09:29 · NY OPEN 09:30-10:59 · MIDDAY 11:00-13:59 · CLOSE 14:00-15:59,
ATR = edge_lab ATR (14 prior full RTH ranges).

## Profiles
vp_session.py method: each 1-minute bar's volume spread evenly over its high-low ticks; POC = the busiest tick; value area = 70 % of
volume grown from the POC. The exact-data check (2026-11-06, 743 sessions of MBO trades) found VAL / VAH within 4 ticks of exact at the
median, the POC within 11 ticks but on the wrong of two peaks ~1 day in 10 — POC features carry that noise. Prior profile = the previous
FULL RTH session (≥ 350 bars from 09:30); "the day before" = the full session before that.

## Features (known before each session)
VP1 session open above prior VAH (vs inside, contrast) · VP2 below prior VAL (vs inside, contrast) · VP3 (session open − prior POC) ÷ ATR
(signed, terciles) · VP4 |session open − prior POC| ÷ ATR · VP5 prior VA width ÷ ATR · VP6 POC migration (prior POC − the POC the day
before) ÷ ATR · VP7 overlap of the prior two value areas (share of the narrower one covered) · VP8 prior RTH close location inside the
prior VA ((close − VAL) ÷ (VAH − VAL)). MIDDAY and CLOSE also: VP9 (today's developing RTH POC at the session start − the session open)
÷ ATR · VP10 share of today's RTH minutes so far spent inside the prior value area.
## Targets / test / decision
T1 direction (session return ÷ ATR), T2 size (range ÷ ATR), T3 trend (efficiency ≥ 0.55). Top vs bottom tercile (cuts from 2010-18;
VP1 / VP2: the contrast itself), Welch t. BH-FDR q 0.05 over all tests in 2010-18; REPLICATED = FDR in discovery AND same sign with
p ≤ 0.05 in 2019-22 AND 2023-26. Directional survivors: effect at today's ATR (307) vs 1.36-pt cost ("tradeable-sized" ≥ 2 × cost) and
ES same sign 2019-26. Nothing changes in any book.

## Behaviour table (descriptive)
NQ and ES, per era: when the RTH opens OUTSIDE prior value (above VAH / below VAL): P(trades back into value), P(then touches the far
edge — the "80 % rule" as a touch rate), P(prior POC touched), median minutes to each; opening inside: P(POC touched). Per session:
P(the session ends inside prior value).

## Results
(appended after the run)
Run 2026-11-06 (research/programs/vp_behaviour_scan.py → out/vp_behaviour_scan.txt). 132 tests; 39 FDR-significant in 2010-18;
**31 REPLICATED — every one a SIZE pattern. DIRECTION 0, TREND 0** (the only FDR-significant directional test in 2010-18 — LONDON after a
wide prior value area, +0.055 ATR — was −0.034 / −0.007 later).
Size patterns, all five sessions where tested: a WIDE prior value area → bigger session (+0.08 to +0.18 ATR); opening FAR from the prior
POC → bigger (+0.07 to +0.15); opening BELOW prior value / below the POC → bigger (+0.07 to +0.20; the down-market volatility asymmetry
seen in 2026-11-06_session_patterns.md); a POC that moved DOWN from the day before → bigger (−0.06 to −0.16 for "moved up"); a prior
close low in value → bigger. MIDDAY / CLOSE: today's developing POC above the session open → bigger (+0.09 to +0.14); CLOSE after an
open above prior VAH → smaller (−0.08 to −0.11). No pattern is tradeable as direction.
Behaviour table (RTH vs prior value; NQ 2010-18 / 2019-22 / 2023-26, ES alike): open above VAH → back in value 59 / 59 / 67 % (median
15-19 min); open below VAL → 68 / 62 / 64 % (12-16 min); after re-entry the FAR edge is touched only 41-44 % of the time (25-29 % of all
outside opens, median ~85-105 min) — the "80 % rule" is a ~42 % rule here; prior POC touched 41-46 % from outside, 75-81 % from inside
(median 3-4 min). Sessions ending inside prior value: ASIA 39-45 %, LONDON 31-35 %, NY OPEN 28-29 %, MIDDAY 23-27 %, CLOSE 20-24 %.
