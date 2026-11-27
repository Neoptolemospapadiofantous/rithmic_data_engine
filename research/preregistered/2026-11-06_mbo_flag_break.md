# 2026-11-06 — The full MBO order book at the gap-side wick-flag break (written before any data is looked at)

Founder: "we want to find that edge no one has" → idea #2: what the order book does in the seconds around a flag's break, which
retail charts cannot show. Read-only; research/programs/mbo_flag_break.cpp (features) + mbo_flag_break_score.py (analysis).

## Trades and data
Arm D (gap side) replay research/programs/out/flag_pullback/nq_break.csv, entries 2023-03-01 → 2026-03-19 (the MBO archive,
/home/theone/Desktop/bot/data/raw/mbo, Databento GLBX NQ.c.0 MBO). The cache bars are ET wall clock, MBO timestamps UTC — converted with
the ET offset of the day and checked on trades (the MBO prints must reach the trigger inside the entry minute; trades where they do not
are excluded and counted).
## The break and the features (all known AT or BEFORE the break — no look-ahead)
BREAK = the first trade print at or through the trigger (≥ trigger for longs, ≤ for shorts) inside the entry minute.
(a) SIZE_AT_TRIG: displayed size resting at the trigger price on the far side (ask for longs) just before the break; SIZE_BEST: at the
    best far-side level. (b) PULL30: that trigger level's size 30 s before the break, and the share of its decrease since then that was
    CANCELLED vs EXECUTED (CANCEL_SHARE). (c) AGG10 / AGG60: aggressor volume in the trade's direction ÷ all volume, 10 s and 60 s before.
(d) IMB5 / IMB10: (same-side depth − far-side depth) ÷ total within 5 / 10 ticks of the mid just before (+ = support behind the trade).
(e) ICEBERG: volume executed at the trigger price in the 60 s before the break ÷ the largest displayed size there in that window.
(f) SPEED: trades in the last 10 s ÷ (trades in the prior 60 s ÷ 6).
CONTROL moment (reported, not decisive): the same features at the first print 2 ticks inside the flag from the trigger (longs:
trigger − 0.5) in the 5 minutes before the break — to see what is specific to the break.
## Outcome and test
Net R per trade at today's cost (research/programs/flag_pullback_score.py formula, ATR from inputs_20261106) and target-hit.
DISCOVERY 2023-03 → 2024-09, CONFIRMATION 2024-10 → 2026-03. Per feature: tercile cuts on discovery; top − bottom R per trade (Welch);
BH-FDR q 0.05 across all features in discovery. PASS = FDR-significant in discovery AND the same sign with p ≤ 0.05 in confirmation AND
the kept trades' total R (top tercile, or bottom if the sign is negative) not lower than all trades' total. Expected ~250-300 trades:
if a period holds fewer than ~100, the verdict is "too small to conclude", stated plainly.

## Results
(appended after the run)
Run 2026-11-06 (mbo_flag_break.cpp over 37 MBO months → out/mbo_flag_break/features.csv; mbo_flag_break_score.py → score.txt).
311 arm-D trades in the MBO period; 8 dropped (holiday / half days with no ATR row, as in flag_pullback_score.py), 2 with no print at the
trigger inside the window, **301 scored** — DISCOVERY 159 (+0.337 R/trade, target-hit 15 %), CONFIRMATION 142 (+0.357, 15 %). The
conversion check held: every break print fell inside the entry minute (median 6.1 s in, max 60.0 s).
**Nothing passes; no feature is FDR-significant in discovery.** Top − bottom tercile, R/trade (Welch p), discovery | confirmation:
SIZE_AT_TRIG −0.29 (0.67) | −0.06 (0.94); SIZE_BEST −0.59 (0.31) | +1.11 (0.19); size 30 s ago −0.05 | −0.49; AGG10 +0.32 (0.60) |
−0.09; AGG60 −0.09 | −0.20; IMB5 +0.74 (0.19) | −0.34; IMB10 +0.49 | −0.21; ICEBERG +1.29 (0.017, not FDR) | +0.64 (0.26);
SPEED +0.62 (0.30) | −0.14; PULL30 −0.42 (0.48) | +1.27 (bottom tercile n 5). Signs flip between periods on 7 of 10.
CANCEL_SHARE is degenerate by construction: the break IS the first print at the trigger, so nothing executes there before it — every
decrease at the trigger level beforehand is a cancel (median 1.00 at target, stop and control alike); not tested.
Book at the break (medians, target vs stop vs CONTROL 2 ticks inside the flag): resting size at the trigger 3.5 / 4 / 5 lots;
best far level 3 / 3 / 2; the trigger level held 9.5 / 8 lots 30 s earlier (control 4) — the level is PULLED before the break, on
winners and losers alike; aggressor share 10 s 0.59 / 0.58 (control 0.54); depth within 5 ticks −0.19 / −0.16 (control −0.04: the
book is heavier on the FAR side at every break); prints at the trigger in the prior 60 s ÷ max shown 0.12 / 0.08; trade speed 0.99 /
1.00. The book at a break looks the same whether the trade reaches the target or stops — what differs from the control moment
(pulled offer, more aggression, heavier far side) is common to all breaks. Sample is ~150 per period: a small effect cannot be ruled
out, a usable one (≥ 0.3 R between terciles, both periods) is not there.
