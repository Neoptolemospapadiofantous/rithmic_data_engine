# VIX and dealer gamma as regimes on the two 2026-11-29 passes (pre-registered 2026-11-29, before any run)

Founder: "also test vix and gamma. and explain in detail why it cant be used."

## Why
VIX ≥ 20 is the one regime filter in the plan (weak-day long). Dealer gamma failed as a regime on the four plan trades (2026-11-28, 0 of
12; it reads range, not direction). The two trades that passed today — the combined one-a-day book and the S4 day short with a stop — were
never split by either. Do they earn more (or less) in a VIX or gamma regime, consistently enough to be a filter?

## Trade lists (results unchanged)
- COMB: the combined book, cell T0.10 / S0.30, exactly as `combined_highwr.py` (2010-07 → last session). R = net points ÷ (0.30 × ATR).
- S4: the S4 day short with a stop, edge_lab walk-forward trades of `ideas/s4_short_stop.json` (2010-07 → 2024-12), exported by repeating
  the same deterministic edge_lab run with `--trades` into `out/vix_gamma_new_passes/`. R = (gross points − 0.25) ÷ stop points.

## Regimes, known before 09:30 of session D — 7 reads per list, 14 in all
VIX = Cboe close of the last session before D (`data/regime/VIX_History.csv`, `VIX3M_History.csv`).
- V1 VIX ≥ 20.  V2 VIX in the top third of its prior 250 sessions.  V3 VIX rose on the prior session (close > the close before).
- V4 VIX ≥ VIX3M (term structure inverted).
Gamma = exactly the 2026-11-28 measure (`dealer_gamma_trades.py`'s option-table code, reused unchanged: NQ.OPT quarterly options, OI and
settlement known at 09:00 ET, Black-76): G1 short gamma (NET in the low third of 250 sessions), G2 gamma falling over 5 sessions,
G3 small gamma (SIZE below its 250-session median). Data ends 2026-11-09 (G unknown after).

## Verdict per read (the rules of 2026-11-26 / 2026-11-28) — a candidate needs all
1. ≥ 30 kept and ≥ 30 rest trades in P1 (2010-19) and in P2 (2020 →).
2. kept − rest has the same sign in P1, P2 and L2 (2024-11-06 →).
3. P1 two-sided random-drop p (3,000 draws, seed 20261129) ≤ 0.05 after Holm over the list's 7 reads.
4. P2 same test, p ≤ 0.10.
VERDICT: PASS if any read is a candidate, else FAIL. Forward only; no rule change from this run.
Note: S4's own trigger includes "VIX 15-18" (c = 2); V1 and V2 therefore partly read which trigger fired — printed, not corrected.

## Printed without a verdict
Coverage of each regime per list; mean R kept / rest per period.

Program research/programs/vix_gamma_new_passes.py → out/vix_gamma_new_passes.txt. One run.
