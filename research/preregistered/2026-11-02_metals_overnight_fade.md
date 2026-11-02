# 2026-11-02 — METALS M6: NY fades the overnight move (pre-registered before data; method in common_method)
Why: a documented pattern (2000s–2010s) has gold's returns earned outside NY hours and given back in NY; if NY dealers lean against
the Asia/London move, the move 18:00 → 08:20 should partly reverse after the COMEX open.
Signal: m = open(08:20) − open(18:00 prior) in ATR; |m| ≥ thr → trade −sign(m) at 08:20.
Grid: thr ∈ {0.2, 0.4} × stop ∈ {0.25, 0.5} ATR × target ∈ {1R, 2R} = 8 variants. Gold.
