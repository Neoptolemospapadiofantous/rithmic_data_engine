# 2026-11-06 — The Globex weakness hold, re-validated to today's standard and fitted to the Lucid rules (written before the run)

Founder: "there must be a globex strategy". The one Globex trade with evidence is ours (docs/strategy_weakness_vix_book.md, 2026-10-11):
weak close + VIX fear gate → long at the 18:00 ET reopen → exit 15:55 the next afternoon. It was parked as research-only because
TRADEIFY requires flat by the close. LUCID (support article 11404729, read 2026-11-06): "All positions must be closed by 4:45 PM EST"
and trading resumes at 6:00 PM — an 18:00 → 15:55 position never crosses 4:45 PM, so it appears allowed (to confirm with Lucid support
before money). Read-only; research/programs/weakness_hold.py.

## Spec (frozen from the 2026-10-11 document — no change, no tuning)
Signal at the 16:00 RTH close of day d — ANY WEAKNESS: IBS < 0.3 (close in the bottom 30 % of the RTH range) OR 2-day Wilder RSI of
RTH closes < 20 OR two consecutive lower RTH closes OR a fear day (close ≤ open − 1 × ATR14). GATE (CBOE VIX close of day d, known by
18:00): VIX ≥ 18 OR VIX up > 10 % over 5 sessions OR VIX in the top tercile of its trailing 252 closes. ENTRY: long at the 18:00
reopen (the next trading day's first Globex bar). EXIT: 15:55 that trading day. No stop. One position.
Cost: $4.82 per MNQ round trip (the document's), real points; MAE = the lowest low between entry and exit.

## V1 Re-validation (decisive)
NQ 2010-07 → 2026-11-05 (bars data/edge_lab/cache), per MNQ: trades/yr, avg $, PF, years positive; eras 2010-18 / 2019-22 / 2023-26;
ES the same. Control: 200 random entries per trade at 18:00 → 15:55 on a NON-signal session of the same year. Day-only form (09:30 →
15:55, same signal) reported alongside.
PASS: avg > 0 in all three eras on NQ, pooled t ≥ 3, beats the random 18:00 entries by ≥ $15 / MNQ with p ≤ 0.01, ES avg > 0 2019-26.

## V2 Lucid fit (reported; the decision is the founder's)
The audited Lucid Flex 50K model (account_per_strategy.account; 50 % add-on, DLL on, fee $90.20), the hold's trade booked on its exit
day with that day's worst = the trade's MAE (conservative: the model breaches intraday). Plans: the hold ALONE at 1 / 2 MNQ (both
phases); the hold as the fourth account next to Book M (M · M · C · H, funded = gap retest as in the plan); and the plan's L8
(M · M · C · W) for comparison. Edge kept 50 % and 0 %, 2019-24 and 2025-26 (windows ending by 2026-01-28).

## Results
(appended after the run)
Run 2026-11-06 (research/programs/weakness_hold.py → out/weakness_hold.txt).
**V1 PASS.** NQ 957 trades (60/yr), +$50.4 / MNQ, PF 1.55, 16 / 17 years positive, t +4.2; eras +$10.2 (t 1.9) / +$69.1 / +$116.4.
Random 18:00 → 15:55 longs on non-signal sessions of the same years: −$28.0 → rule − random +$78.4, p < 0.001. Day-only (09:30) form
+$3.8 / +$51.1 / +$63.7 — the overnight part carries ~30-45 % of it. ES +$6.1 (PF 1.23; 2019-26 +$13.3). MAE per MNQ: median −$113,
p90 −$566, p99 −$1,214 (no stop — the risk is a crash day bought on weakness).
Honest limits: this rule was FOUND by searching the same 2010-26 data (2026-10-11), so V1 is a replication, not out-of-sample; most of
the edge is 2019-26 (2010-18 t 1.9). FORWARD paper since 2026-10-12 (label tradeify, paper units): anyweak_h1 −$1,917 (9 trades),
anyweak_h1__vixany −$537 (5), wc_ibs30_h1 −$1,076 (7), fear18_h2 / h3 +$1,716 / +$1,719 (3 each) — small, mostly negative, and the
11-05 crash (−5 %) landed on a weakness entry from 11-04 (anyweak_h1__vix20 −$2,003 on one trade).
V2 (reported): ALONE the hold cannot carry a Lucid Flex 50K (1 MNQ: never 59 % / 83 %; 2 MNQ: 82 % / 83 %, 2019-24 / 2025-26). As the
FOURTH account next to Book M (M · M · C · H): 1 MNQ paid ≤ 6 mo 68 % / 77 %, never 8 % / 23 %; 2 MNQ 71 % / 83 %, never 10 % / 17 % —
vs the plan's L8 (M · M · C · W) 69 % / 73 %, never 9 % / 27 %. Same in 2019-24, a few points better in 2025-26 (30 starts). At zero edge
the H(2) lineup keeps 52 % / 57 % paid ≤ 6 mo. Legality on Lucid: flat by 4:45 PM ET — an 18:00 → 15:55 hold never crosses it; to confirm
with Lucid support before any money.
