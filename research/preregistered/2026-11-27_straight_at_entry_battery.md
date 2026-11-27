# Is the morning "straight" at the entry? Six new measures + the benchmark (pre-registered 2026-11-27, before any run)

Founder 2026-11-27: "there must be a differentiator where we are ranging or trending" → "what else can we test to get to straight" → "test all".
Seen before this file (descriptive, same day): flags earn +1.6 … +1.85 R on days that END as trend days and −0.7 R on range days; the
replay's session-straightness at the entry doubles the chance of a trend day in both periods but lifts the flags' result only in 2020-26
(+0.92 vs ~+0.2 R; 2010-19 +0.35 vs +0.30).
**Dropped from the list I gave the founder, because the ledger already has them:** megacap breadth at the entry (2026-11-22 F1 and
2026-11-26 X3 / X4: flips by period) and NQ + ES (+ megacaps) agreeing (2026-11-22 F3: passed by the letter, failed its confirmation).

## Measures — all from the market's own 1-minute bars 09:30 → the minute before the entry (≥ 15 bars, else no reading)
Oriented so that HIGHER = straighter. s = the trade's side.
- **EFF (benchmark)** |last close − 09:30 open| ÷ sum of |1-minute close changes|.
- **VR** variance ratio: variance of 5-minute log returns ÷ (5 × variance of 1-minute log returns) (≥ 20 bars).
- **NEWX** share of 5-minute blocks since the open that made a new session extreme on side s.
- **PULL** minus the deepest pullback against side s so far ÷ the session range so far.
- **VSIDE** share of minutes that closed on side s of the session VWAP.
- **VX** minus the number of VWAP crossings per 30 minutes.
- **GAP** (yes / no) the morning gap is on side s and has not been filled (the prior 16:00 close not traded) by the entry.
kept = the measure at or above its 2010-19 median on that list (GAP: yes).

## Lists
NQ: FLAGS (deployed arm F; entry minute from the replay) and HOLD (10:00). Confirmation twins on ES: flags_abkcfg_trades_ES.csv and
out/hold_es_edge_lab hold_es (ES bars, ES medians, cost 0.10 pt). R = (gross − cost) / stop distance.

## Verdict per measure × NQ list (14 reads) — CANDIDATE needs 1-4, CONFIRMED needs 5 too
1. ≥ 30 kept and ≥ 30 rest trades in P1 (→ 2019) and P2 (2020 →). 2. kept − rest has the same sign in P1, P2 and L2 (2024-11-06 →).
3. P1 two-sided random-drop p (3,000 draws, seed 20261127) ≤ 0.05 after Holm over the list's 7 reads. 4. P2 p ≤ 0.10.
5. On the ES twin: kept − rest has the candidate's sign in P1 and P2, and the two-sided random-drop p over all ES trades ≤ 0.10.

## Printed without a verdict
For each measure: the share of kept vs rest days that END as trend days (|close − open| ÷ range ≥ 0.6), per period; and kept − rest INSIDE
the benchmark's straight half in 2020-26 (does it add to EFF).

Program research/programs/straight_at_entry_battery.py → out/straight_at_entry_battery.txt. One run (SMOKE=1: counts only).
