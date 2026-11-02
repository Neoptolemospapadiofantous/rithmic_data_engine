# 2026-11-02 — METALS M7: gold–silver divergence at 10:00 (pre-registered before data; method in common_method)
Why: gold and silver are driven by the same dollar/real-rate news; when they move apart in the first US hours the gap tends to close
(arbitrage of a tightly linked pair). Trade gold toward silver.
Signal: g, s = (close(09:59) − open(08:20)) / ATR for each. sign(g) ≠ sign(s) and |g − s| ≥ thr → trade gold in sign(s), entry 10:00.
Grid: thr ∈ {0.3, 0.5} × stop ∈ {0.25, 0.35} ATR × target ∈ {1R, 2R} = 8 variants. Gold.
TOTAL variants in the metals lane: 24 + 32 + 8 + 8 + 8 = 80.
