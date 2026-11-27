# 2026-11-06 — The Globex weakness hold: a stop, a 09:30 exit, and an overfitting check (written before the run)

Founder: "test all" (after: a stop could let the hold carry more size; the overnight part carries ~30-45 % of the edge; the hold was
picked from a large October search). Read-only; research/programs/hold_stop_exit.py, reusing weakness_hold.py's trades() (spec frozen:
2026-11-06_weakness_hold_globex.md — weak close + VIX fear gate → long at the 18:00 reopen; NQ 2010-07 → 2026-11-05; $4.82 per MNQ RT).

## T2 STOP
Exit 15:55 plus a stop at entry − k × ATR (k = 0.5, 1.0, 1.5; ATR = the exit day's edge_lab ATR, inputs_20261106), checked on the
1-minute lows from the entry (ASIA → LONDON → RTH to 15:55); a stop fills at the stop price − 0.5 pt.
## T3 EXIT 09:30
Exit at the 09:30 open, with no stop and with each stop (checked up to 09:29).
For every variant: $ per MNQ, PF, eras 2010-18 / 2019-22 / 2023-26, MAE distribution, vs the no-stop 15:55 base.
## Lucid fit (each variant)
The audited model as in weakness_hold.py V2 (FA.FEE = 90.20, 50 % add-on, DLL on; the trade booked on its exit day, worst = its MAE —
capped at the stop for stop variants — ATR-scaled like the plan legs). The hold ALONE at 1 / 2 / 3 / 5 MNQ; the 4th account
(M · M · C · H) at 1 / 2 / 3 MNQ; 50 % and 0 % edge; 2019-24 and 2025-26 (windows ending by 2026-01-28). P(paid ≤ 3 / ≤ 6 months),
P(never), median net.
## Decision (fixed now)
A stop / exit variant "improves the hold" only if its $ per MNQ is ≥ 80 % of the base in BOTH 2019-22 and 2023-26 AND, on Lucid, it
raises the 4th-account P(paid ≤ 6 months) at the same size or reaches the base's P(never) at a larger size. Otherwise the base stays.
## T4 OVERFITTING (report only)
Deflated Sharpe (research/programs/flag_dsr.py method) of the base hold's monthly $ series 2010-26 at N = 30, 100, 300, 1,000, 3,000;
V_null = 1 / (T − 1) and V_emp = the variance of the monthly Sharpe across the T2 / T3 variants computed here (stated as a lower bound —
they are near-copies of one rule). Reported: the N at which DSR falls below 0.95, read against the October search size
(docs/intraday_search_2026-10-11.md: ~16.5k fleet variants, ~30 direct tests, a 7-family daily sweep).

## Results
(appended after the run)
Run 2026-11-06 (research/programs/hold_stop_exit.py → out/hold_stop_exit.txt; weakness_hold.py got an import guard — its output re-run
and diffed: unchanged).
T2 / T3, $ per MNQ (2010-18 / 2019-22 / 2023-26), MAE p90 / p99: base 15:55 no stop +10.2 / +69.1 / +116.4, −566 / −1,214 · stop 0.5 ATR
+4.6 / +34.0 / +47.0, −291 / −444 · stop 1.0 +6.8 / +52.8 / +89.8, −467 / −805 · stop 1.5 +8.5 / +59.6 / +100.7, −529 / −1,073 · exit 09:30
no stop +1.6 / +13.2 / +47.8, −347 / −774 (stops at 09:30: no better). The 15:55 exit is worth keeping: the 09:30 form keeps 19-41 % of the $.
Decision rule: only the **1.5 × ATR stop "IMPROVES"** ($ 86 % / 87 % of the base; Lucid 4th account at 50 % edge 2019-24: ≤ 6 mo 68 %
never 7 % at 1 MNQ vs 68 % / 8 %; 2025-26 identical to the base). Honest reading: that pass is marginal — the rule's "Lucid better
somewhere" clause is loose, and the gain is 1 point of P(never). No stop unlocks size: ALONE every variant still has P(never) 50-100 %
at 1-3 MNQ and 92-100 % at 5 MNQ; as the 4th account 1-3 MNQ are within ±3 points of each other.
T4 DSR (monthly $, T 197, SR +0.349, skew +3.0, kurtosis 21): V_null → DSR ≥ 0.95 up to N = 4,229 searches; V_emp (spread of the 8 stop
/ exit variants, near-copies, so a lower bound on the true spread) → only up to N = 524. The October work is ~30 direct tests + a
7-family daily sweep + 16.5k fleet variants: counting the targeted daily work (hundreds) the hold survives under V_null and is
borderline under V_emp; counting the whole fleet (16.5k) it does not. It is far sturdier than the gap-side flags (≤ 96 searches), not proof.
