# The 10:00 momentum trade with a target of 0.05 and 0.075 ATR (pre-registered 2026-12-16, before any run)

Founder 2026-12-16: "test the 10:00 entry with a smaller target for higher win rate" → (the 0.10–0.20 grid of 2026-11-28 shown) →
"test the 0.05 and 0.075 ATR targets".

Program m10_atr_tiny_target.py = `m10_atr_highwr.main()` unchanged, with the grid T ∈ {0.05, 0.075} × S ∈ {0.30, 0.45, 0.60} (6 cells),
its own output file and random-side seed 20261216. Same side rule, entry (10:00 open), fills (cost 0.25 pt, 1 tick slippage on entry and
stop / time exits, stop first inside a bar), periods (FIT 2010-07 → 2019, CHECK 2020–24, SEEN 2025 → last session, already looked at on
this side), the same four pass conditions (≥ 30 trades and ≥ 80 % win in FIT and CHECK; mean net > 0 in FIT, CHECK, SEEN; random-side
p ≤ 0.05 after Holm over the 6 cells) and the same Lucid Pro 50K print.
Expected before the run: a higher win rate than 0.10 ATR, a smaller gap to the random side, and cost a larger share of each win —
in 2010–15 the target is only 1–4 points. VERDICT PASS if any cell passes; no rule change from this run.
