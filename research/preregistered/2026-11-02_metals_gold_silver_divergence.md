# 2026-11-02 — METALS M7: gold–silver divergence at 10:00 (pre-registered before data; method in common_method)
Why: gold and silver are driven by the same dollar/real-rate news; when they move apart in the first US hours the gap tends to close
(arbitrage of a tightly linked pair). Trade gold toward silver.
Signal: g, s = (close(09:59) − open(08:20)) / ATR for each. sign(g) ≠ sign(s) and |g − s| ≥ thr → trade gold in sign(s), entry 10:00.
Grid: thr ∈ {0.3, 0.5} × stop ∈ {0.25, 0.35} ATR × target ∈ {1R, 2R} = 8 variants. Gold.
TOTAL variants in the metals lane: 24 + 32 + 8 + 8 + 8 = 80.

## Results (2026-11-03) — FAIL
The signal is rare: 126 qualifying days at thr 0.3 and 20 at 0.5 in 2010-24, so it can never reach 20 trades/yr. WF 63 trades, WR 33.3 %,
PF 0.40, −$22.84/micro, net −$1,439, controls p 0.997 / 0.987. 0 of 8 variants net-positive; gross −0.25 … −0.01R. Gold does not close
the gap toward silver by the 10:00 entry rule. Holdout not opened.
