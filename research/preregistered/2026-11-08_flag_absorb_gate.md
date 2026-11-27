# 2026-11-08 — Gating arm-D flags on flag-extreme ABSORPTION (written before the run)

Founder: "sure [run the absorption gate]. but there has to be something we can utilize." The 2026-11-07 LOB formation study
left one hypothesis: FLAG_ABSORB (volume executed within 2 ticks of the flag's extreme ÷ the largest size displayed there —
hidden absorption) was the same sign in discovery and confirmation (+0.88 / +1.52 R top−bottom tercile, conf p 0.028) without
reaching FDR. This tests it as a GATE, the way it would be used.

## Rule and data (fixed now)
Gate: SKIP an arm-D gap-side wick flag whose FLAG_ABSORB is in the BOTTOM tercile (the pullback's extreme trades heavy volume
against little displayed size — nobody defending it). The tercile cut is computed on DISCOVERY (2023-03 → 2024-09) only and
applied to both periods. Also tested the same way, as the second hypothesis: FLAG_IMB_DRIFT (skip bottom tercile). Data:
out/flag_lob_form/features.csv + the replay outcomes (232 trades, 2023-03 → 2026-03 — the MBO window; there is no older MBO,
so no longer history and no ES: stated plainly).
## Judging (fixed now)
Per gate vs all 232 trades: net R per SESSION (sessions of the MBO window, no-trade = 0) at today's cost. PASS = per-session R
higher in BOTH halves (discovery AND confirmation) AND the kept trades' total R ≥ 90 % of the unfiltered total AND a
paired-session bootstrap over the pooled window (5000 draws, seed 20261108) p ≤ 0.05, BH-FDR q 0.05 across the 2 gates.
A PASS is still only a hypothesis for a forward paper variant — a live LOB gate additionally needs a live NQ MBO/MBP feed,
which does not exist today (the archive ends 2026-03; the collector records BBO/ticks only). That cost is the founder's call.

## Results
(appended after the run)
Run 2026-11-08 (programs/flag_absorb_gate.py → out/flag_absorb_gate.txt). **Both gates FAIL.**
flag_absorb (skip bottom tercile, cut 0.167 from discovery): keeps 177/232 trades and 102 % of the total R — the dropped
trades ARE the net losers — but per session it is −0.0056 in discovery / +0.0099 in confirmation (p 0.46): the effect is
concentrated in the confirmation half it was hinted by, not stable. flag_imb_drift (cut −0.149): 160/232 kept, 97 % of total
R, −0.0061 / +0.0013, p 0.53. Conclusion: the absorption hint was real in the confirmation half but does not hold as a
trading gate over the full window. LOB gating of the wick flags is closed: two studies (at-break 11-06, formation 11-07) plus
this gate test — 47 features / rules, 0 passes. What remains usable from the LOB work is DESCRIPTIVE decision support for the
founder's discretionary flags (Plan A): a live absorption / imbalance-drift readout marks the flags the book is defending —
color for a human, not a filter. That would still need a live MBO/MBP feed; separate decision, founder's call.
