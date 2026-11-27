# 2026-11-02 — METALS M3/M4: London fix reactions (pre-registered before data; method in common_method)
Why: the LBMA auctions (AM 10:30 London, PM 15:00 London) concentrate physical flow; studies report price drifting INTO the fix
and partly reversing after it (positioning unwinds), so the pre-fix move should carry information about the next hour.
Fix time = 10:30 / 15:00 Europe/London converted to New York (moves during the US/UK DST mismatch weeks).
Signal: move m = close(fix−1) − close(fix−W−1) in ATR; |m| ≥ thr. Direction ∈ {fade (−sign m), follow (+sign m)}, entry at the fix minute.
Grid: W ∈ {30, 60} min × thr ∈ {0.10, 0.20} ATR × direction {fade, follow} × target ∈ {1R, 2R}, stop 0.25 ATR = 16 variants per fix.
M3 = PM fix (≈10:00 ET), M4 = AM fix (≈05:30 ET). Gold only. 32 variants.

## Results (2026-11-03) — FAIL both fixes
**M3 PM fix (≈10:00 ET)**: WF 1,386 trades (92/yr), WR 44.5 %, PF 0.91, −$2.50/micro, net −$3,470, 4/15 years, controls p 0.35 / 0.33;
0 of 16 variants net-positive 2010-24. **M4 AM fix (≈05:30 ET)**: WF 557 trades (37/yr), WR 40.9 %, PF 0.96, −$1.41/micro, net −$784,
5/15 years, controls p 0.13 / 0.30. M4 is the only place in the lane with any sign: 5 of 16 variants net-positive over the full period,
all FADE (best W=60 thr 0.2 fade 2R +$1,840 on 253 trades, +0.020R/trade; follow is the mirror image and loses) — but the walk-forward,
which picks from the past only, loses, and the controls are not clean. Not a candidate; holdout not opened.
