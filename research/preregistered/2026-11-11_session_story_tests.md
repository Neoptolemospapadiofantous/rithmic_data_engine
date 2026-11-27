# Session-story tests T1-T4 (pre-registered 2026-11-11, before any run)

Founder: "test all" — the four open ideas from the session stories (research/programs/out/session_stories.txt). NQ 1m hole-filled
cache (ET epochs), 1 NQ, $5 a round trip (0.25 pt), RTH 09:30-16:00, exits at the 15:54 bar close at the latest, stop first when stop
and target share a bar, stop fills at the stop or the bar open if worse. Periods: FIT 2010-19, JUDGE 2020-24, RECENT 2025-26.
Momentum side = m10_validate.side() (the validated 10:00 rule). Program research/programs/session_story_tests.py → out/session_story_tests.txt.

## T1 — Is the extreme already in? (hold the 10:00 winner past +40)
Momentum days only. Enter at the 10:00 open, stop 40 pts. Exit A: take +40. Exit B: hold to 15:54 (same stop). Exit C: when +40 is first
reached, a logistic model trained on FIT only estimates P(the day's adverse extreme — the low for a long — is already set); hold to
15:54 with the stop moved to entry if P ≥ 0.7, else take +40. Model features at the +40 minute: minutes since 09:30, move since open,
distance from the adverse extreme, minutes since that extreme, VWAP crossings so far, gap — all in ATR, all known at that minute.
Label = the adverse extreme of the whole session is at or before that minute. Control for C: hold a random subset of the +40 trades of
the same size (with the same stop move), 200 seeds. PASS if C beats A in $/trade in FIT, JUDGE and RECENT, AND C beats the random-hold
p95 in JUDGE. Also reported: the model's calibration and AUC on JUDGE.

## T2 — Analog days (the 20 most similar past mornings)
Every day, decision at 10:30. Features: gap, Asia net, London net, first 30 min, first 60 min, VWAP crossings by 10:30, open inside /
above / below yesterday's range (−1/0/+1), levels taken by 10:30, prior VIX (standardised on FIT). Neighbours = the 20 nearest of
strictly EARLIER days (Euclidean). Trade the sign of the neighbours' mean 10:30→15:54 move, enter the 10:30 open, hold to 15:54, no
stop. Controls: (a) 20 random earlier days, 200 seeds; (b) follow the move since the open at 10:30. PASS if net > 0 with t ≥ 2 in FIT and
JUDGE, RECENT > 0, and it beats both controls (a: p95) in JUDGE.

## T3 — Order of levels (overnight high taken first → yesterday's high next?)
Event: the first RTH break of the overnight high happens while yesterday's high is still above and untouched (mirror: overnight low →
yesterday's low). Outcome: yesterday's high touched by 15:54. Control: for each event, 50 other days of the same period, at the same
minute, a phantom level at the same distance in ATR above that day's price; touched by 15:54? PASS (per side) if real − control
≥ +5 percentage points with a bootstrap 95 % CI above 0 in FIT AND JUDGE, and RECENT the same sign.

## T4 — One-sided morning as a filter on the 10:00 momentum trade
Momentum days. VWAP crossings 09:30-10:00 (1m closes vs the cumulative RTH VWAP). Kept = ≤ 1 crossing. Trades: (i) the validated plan
(target 15.25, stop 30) and (ii) hold to 15:54 with a 40-pt stop. PASS (per trade form) if kept beats the rest in $/trade in FIT,
JUDGE and RECENT, the kept days are ≥ 30 % of momentum days, and kept $/yr ≥ 90 % of the unfiltered $/yr in JUDGE.

Four tests, several cells: a lone pass with t < 3 is a candidate, not a result. No change to rules after the run.

## Result 2026-11-11 (after the run; rules unchanged) — 0 of 4 pass (out/session_story_tests.txt)
T1 FAIL: only 62 FIT trades reach +40 (40 pts ≈ 1 ATR then); the model rates nearly every one ≥ 0.7 (JUDGE AUC 0.54, mean P 0.96 vs
0.83 actual), so C = "hold everything with the stop at entry": JUDGE +$458 = the random-hold p95 exactly, RECENT +$109 < take-+40 +$129.
SEEN, NOT A RESULT: exit B (plain hold to 15:54, stop 40) on the momentum side: FIT +$40/tr t 1.10, JUDGE +$521 t 3.79, RECENT +$582
t 2.32, win 35-48 %, worst −$805, max drawdown $6-8.5k — the known 10:00 momentum hold (pd_mom_1000 family), a 40-pt fixed stop is
~1 ATR in FIT and ~0.12 ATR now, so the eras are not comparable; any use needs its own pre-registration with an ATR-scaled stop.
T2 FAIL: −$28 (t −1.8) / +$80 (t 1.1) / −$112; hit 48 / 52 / 48 %; below follow-the-morning (+$170 / +$148) and random neighbours.
T3 FAIL both sides: ON high → PDH real − control −2.5 / −4.1 / +0.7 pp; ON low → PDL +0.7 / +2.6 / −0.5 pp. Levels are not magnets.
T4 FAIL: hold form kept > rest in all three periods (+$74 vs +$13, +$785 vs +$303, +$626 vs +$548) but kept $ share 0.68 in JUDGE
(< 0.9); plan form reversed in RECENT (kept −$2 vs rest +$103).
