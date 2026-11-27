# 2026-11-03 — late-day high-volatility flows: smaller stops for the 14:00 continuation, and a pooled late-day leg (queue items 4-5)
Written BEFORE the run. p2_cont1400 passed edge_lab in-sample but was NOT READY: t 2.2 < 3, holdout 31 trades, and a 0.5-1 ATR stop
(≈ $517/micro) fits no 50K (R11). m3_volctl_close failed only R9 (t 1.6, 26/yr).
(a) p2_cont1400_ss: identical rule, stopk ∈ {0.15, 0.25, 0.35} instead of {0.5, 1.0}.
(b) late_hv_pool: ONE leg, max one trade a day: 14:00, |prior close → 14:00| ≥ k (k ∈ {0.015, 0.02}) → go with the move; else 15:30, after
    a prior-day |move| ≥ 1 ATR → short. stop ∈ {0.3, 0.5} ATR, flat 15:59, !rollwin && !postroll.
Through edge_lab (walk-forward, controls, robustness, ES) and readiness v2 on the full history (holdout 2025+ sealed in the idea).
Bar: readiness RESEARCH-READY (R1-R9 incl. t ≥ 3 and R11 risk fit). Anything less is noted, not used.

## Results (appended) — data/readiness/all/scorecard.csv rows, reports/*__full.md
**Both NOT READY.**
- (a) p2_cont1400_ss: small stops fit a 50K (R11 PASS, $181/micro) and lift R/trade to 0.086, but the setup FAILS edge_lab's controls
  (random timing does as well) and robustness. t 2.12, holdout −0.003 R on 37 trades. The small stop turns it into noise.
- (b) late_hv_pool: edge_lab PASS (890 oos trades, PF 1.21), all controls and robustness pass, holdout +0.049 R on 74 trades, R11 fits.
  But wf 0.0525 R (R2 bar 0.08) and t 2.45 (R9 bar 3). Pooling added trades but diluted the edge: the continuation side is weaker
  per unit of risk than the vol-control short.
- m3_volctl_close re-scored with the current pipeline: R1-R8 PASS (wf 0.081 R, holdout +0.154 R on 32 trades), only R9 fails (t 1.6,
  ~26/yr).
- Verdict: the late-day high-volatility flow is real in points but too thin at our risk sizes. m3_volctl_close is the best of the three,
  and a forward paper record is the only way to grow its n. Closed as a plan leg.
