# 2026-11-02 — METALS M1/M2: path × direction at gold's own key times (pre-registered before data; method in 2026-11-02_metals_common_method.md)
Why: the one NQ survivor is a straight move from the open carried forward. Gold's US session opens at the COMEX open 08:20 ET;
if order flow from the US open drives gold the same way, a straight 08:20→T move should continue.
Rule: anchor = open of the 08:20 bar. At T, eff = |close(T−1) − anchor| / (high − low since 08:20). eff ≥ 0.55 → trade the side of
the move (close vs anchor), entry at T. Grid: T ∈ {09:30, 10:00, 10:30} × stop ∈ {0.25, 0.35} ATR × target ∈ {1R, 2R} = 12 variants.
M1 = gold (MGC), M2 = silver (SIL), the same 12 each → 24 variants.

## Results (2026-11-03) — FAIL both markets
Walk-forward 2010-24 (prior-12-month best of 12, stand aside if ≤ 0): **M1 gold** 1,020 trades (68/yr), WR 44.6 %, PF 0.85, −$4.15/micro,
net −$4,231, 4/15 years positive, controls rand-dir p 0.62 / other-day p 0.71. **M2 silver** 884 trades, WR 44.6 %, PF 0.90, −$8.42/micro,
net −$7,443, 3/15 years, p 0.34 / 0.53. Every one of the 24 variants is net-negative over 2010-24 (best gold T=09:30 stop 0.35 2R
−$1,486, gross +0.038R/trade; best silver T=10:30 −$1,912). The NQ straight-path continuation does not transfer to the COMEX open.
Holdout not opened. Corr with NQ pair ≈ 0. Detail: research/programs/out/metals_wf_2010_24.txt, metals_grid_2010_24.txt.
