# Three regime reads found online — variance risk premium, turbulence / absorption, statistical jump model (pre-registered 2026-11-27, before any run)

Founder 2026-11-27: "check online to see if we can test new things for regimes" → "test all 3".
Sources: Bollerslev-Tauchen-Zhou / Bekaert-Hoerova (variance risk premium, monthly horizons — next-day use is untested in the literature
found); Kritzman-Li turbulence (Mahalanobis distance) and the absorption ratio; Shu-Yu-Mulvey 2024 statistical jump model (a regime
model with a penalty on switching, reported to beat the HMM out of sample). Expected from our ledger: FAIL (every daily regime read so far).
None of these has been computed here before this file.

## Timing (no look-ahead)
Every regime for trading day t uses data up to the close of t−1 only. Trailing statistics end at t−1 (or t−2 where stated).

## A — variance risk premium (VRP)
RV = realised variance of ES: per session, the sum of squared 5-minute log returns 09:30-16:00 plus the squared prior-close → open return;
RV22 = the last 22 sessions' sum × 252 / 22 × 10,000 (annualised, volatility points squared). VRP = VIX close² − RV22, both at t−1.
- **V1** VRP above its median of the last 252 sessions · **V2** VRP below zero (realised above implied) · **V3** VRP higher than 5 sessions earlier.
- **SV1** signed: kept = long when V1 is on, short when it is off (the literature: a high premium precedes higher returns).

## B — turbulence and absorption
y = [NQ return, ES return, VIX log change, 10-year yield change, 2-year yield change] per session (prior close → close; DGS10 / DGS2 from
data/regime/fred_20261126). Turbulence TI = (y − μ)ᵀ Σ⁻¹ (y − μ) for session t−1, μ and Σ from the 252 sessions ending t−2.
Absorption AR = share of variance on the first principal component of the 250-session correlation matrix ending t−1.
- **T1** TI in the top fifth of its last 252 values · **T2** 5-session mean TI above the median of its last 252 values ·
- **A1** AR shift: (15-session mean AR − 250-session mean AR) / 250-session standard deviation of AR > 1 (markets coupling).

## C — statistical jump model (JM)
Features from NQ daily log returns r (after Shu-Yu-Mulvey): ln of the exponentially weighted downside deviation (half-life 10), and the
exponentially weighted mean ÷ downside deviation at half-lives 20, 60, 120. Two states. Fit: minimise Σ‖x_t − μ_{s_t}‖² + λ·(number of
switches) on z-scored features by alternating state paths (dynamic programme) and means, 3 starts (seed 20261127), **λ = 50 fixed here, not
tuned**. Expanding window from the start, first fit after 750 sessions, refit every 20. State for day t = the last state of the optimal
path over the 500 sessions ending t−1 with the fitted centres. "BEAR" = the state with the lower mean return in the fit window.
- **J1** kept = BULL days · **SJ1** signed: kept = long on BULL days, short on BEAR days.

## Lists and reads
HOLD, CASC, FLAGS, GAPR (signed lists) and WEAK (long only, ATR units) — as in 2026-11-27_htf_bias_confirmation.
Unsigned V1 V2 V3 T1 T2 A1 J1 on all five = 35; signed SV1 SJ1 on the four signed lists = 8. **43 reads.**
R = (gross points − 0.25) / stop distance. P1 → 2019-12-31, P2 2020-01-01 →, L2 2024-11-06 →.

## Verdict per read — candidate needs all, else FAIL (rules of 2026-11-26_cloud_plan_new_parts)
1. ≥ 30 kept and ≥ 30 rest trades in P1 and in P2. 2. kept − rest has the same sign in P1, P2 and L2.
3. P1 two-sided random-drop p (3,000 draws, seed 20261127) ≤ 0.05 after Holm over the list's reads. 4. P2 p ≤ 0.10.
Forward only; no rule change from this run. Printed without a verdict: share of days each regime is on, by period; JM switches a year;
NQ's own next-session move (09:30 → 16:00, in ATR) by regime, P1 / P2, with t.

Program research/programs/regime_battery_vrp_turbulence_jump.py → out/regime_battery_vrp_turbulence_jump.txt. One run (SMOKE=1: counts only).

## Amendment 1 (2026-11-27, after the SMOKE counts, before any result) — notes only, no read changed
- The jump model's "BULL" state is on for 25 % of sessions (4.7 switches a year): with λ = 50 and these features the higher-mean state
  is the MINORITY "strong up-trend" state, not the majority state of the paper. It is kept exactly as registered and read as that.
- V2 (premium negative) has fewer than 30 kept trades on HOLD (28 / 21) and WEAK (22 in P1): those two reads will fail on counts.
