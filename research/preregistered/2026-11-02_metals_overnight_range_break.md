# 2026-11-02 — METALS M5: overnight-range break after the COMEX open (pre-registered before data; method in common_method)
Why: the US session brings the volume; a break of the Asia/London range once COMEX opens is the US crowd taking a side.
Overnight range = high/low of 18:00 → 08:19 ET. From the 08:20 bar to 10:59, the first 1-min CLOSE beyond the range → enter that side at
the next bar's open. Grid: stop ∈ {0.25, 0.35} ATR × target ∈ {1R, 2R} × filter on range width ∈ {none, < 0.6 ATR} = 8 variants. Gold.

## Results (2026-11-03) — FAIL
WF 2010-24: 1,023 trades (68/yr), WR 40.9 %, PF 0.82, −$6.52/micro, net −$6,673, 2/15 years positive, controls rand-dir p 0.97 / other-day
p 0.91 (worse than random). 0 of 8 variants net-positive; gross ≈ −0.02 … +0.01R per trade. The range includes the 18:00 reopen bar,
whose bid-only range is 2.35x normal (common_method Results) — moot, the rule fails. Holdout not opened.
