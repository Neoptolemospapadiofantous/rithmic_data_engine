# 2026-11-02 — METALS M6: NY fades the overnight move (pre-registered before data; method in common_method)
Why: a documented pattern (2000s–2010s) has gold's returns earned outside NY hours and given back in NY; if NY dealers lean against
the Asia/London move, the move 18:00 → 08:20 should partly reverse after the COMEX open.
Signal: m = open(08:20) − open(18:00 prior) in ATR; |m| ≥ thr → trade −sign(m) at 08:20.
Grid: thr ∈ {0.2, 0.4} × stop ∈ {0.25, 0.5} ATR × target ∈ {1R, 2R} = 8 variants. Gold.

## Results (2026-11-03) — FAIL
WF 2010-24: 1,034 trades (69/yr), WR 45.5 %, PF 0.89, −$4.17/micro, net −$4,309, 4/15 years, controls p 0.69 / 0.64. 0 of 8 variants
net-positive (best thr 0.2 stop 0.25 2R −$4,392, gross +0.034R). The overnight move is not faded after the COMEX open in 2010-24. The
anchor is the 18:00 open, missing on ~32 % of days in the bid-only file (opn() takes the first bar ≤ 5 min later) — diagnostic in
common_method Results; does not change a FAIL. Holdout not opened.
