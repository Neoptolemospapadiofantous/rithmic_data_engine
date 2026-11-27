# 2026-11-05 — Gap-side flags: does the edge survive the search that found it? Deflated Sharpe Ratio (written before the run)

Founder: "we were checking for overfitting" → "do this as well". The PBO test (2026-11-05_flag_pbo.md, PBO 0.07) judged only the
choice among 23 EXITS of the gap-side rule. It does not judge the rule itself: "take a flag only on the side of the 09:30 gap" was
found on the same 2010-26 history after roughly 250 searches of the flags (shapes, confluences, exits, windows, accounts). This asks
whether the gap-side result is still significant once that search is counted. Read-only; research/programs/flag_dsr.py.

## Method
Deflated Sharpe Ratio (Bailey & López de Prado 2014). Candidate = the base gap-side rule (arm D, measured-move target,
s_wick_t_1_x_0, the replay used by the PBO test). Return series = MONTHLY net R (own stop, today's cost: 1.36 pt round trip + 0.5 pt
on stop exits, scaled to today's ATR 307 — the same formula as flag_pbo.py / flag_r_levers.py), 2010-07 → 2026-10, months with no
flag = 0. SR = mean / sd of that series (not annualised); γ3 skew, γ4 kurtosis (non-excess) of the same series; T = months.
Expected maximum Sharpe of N trials with no edge:
  SR0 = sqrt(V) · [(1 − γ) Φ⁻¹(1 − 1/N) + γ Φ⁻¹(1 − 1/(N e))], γ = 0.5772 (Euler–Mascheroni).
DSR = Φ( (SR − SR0) · sqrt(T − 1) / sqrt(1 − γ3 SR + (γ4 − 1)/4 · SR²) ).
Two values of V (the variance of Sharpe across the trials), both reported:
  V_null = 1 / (T − 1) — the spread of a no-edge Sharpe estimate over T months (trials treated as independent, no edge).
  V_emp  = the variance of the monthly Sharpe across every flag trial series on disk (the 23 PBO exit variants + the all-flags,
           gap, arm-D, trail and 1R/2.0 max-1/2/5 replays and their flipped-direction twins). These trials are strongly correlated,
           so V_emp is a lower bound on the true spread — reported, not relied on alone.
N: the primary count is 250. Sensitivity: N = 25, 50, 100, 250, 500, 1000. Secondary read: the same on PER-TRADE net R (T = trades).

## Decision (fixed now)
- PASS: DSR ≥ 0.95 at N = 250 under BOTH V_null and V_emp (monthly series). The +0.3 R gap-side edge is then unlikely to be a
  product of the search; the plan (track A / B) stays as it is.
- FRAGILE: DSR ≥ 0.95 only at N ≤ 100. The edge is real only if the search was much narrower than we believe — quote it as
  "probably smaller than +0.3 R", and weight the forward test and the journal over the backtest.
- FAIL: DSR < 0.95 at N = 100. The backtest number cannot be trusted at all; only forward data (wf_gap paper, arm D dry, the journal)
  decides, and the 2-week track-A test reads the journal against zero edge, not +0.3 R.
Also reported, not decisive: the minimum N at which DSR falls below 0.95 ("how many searches the edge can absorb").

## Results
(appended after the run)
Run 2026-11-05 ~12:55 Cyprus as written (research/programs/flag_dsr.py → out/flag_dsr.txt; 34 trial series, 196 months 2010-07 →
2026-10; trial files = the PBO session's 23 exit replays + 11 replays from research/programs/out, copied together into one directory).
Candidate s_wick_t_1_x_0: 1,445 trades, monthly mean +2.15 R, monthly SR +0.286, skew +0.89, kurtosis 4.1; PSR(SR > 0) 1.000.
- V_null (0.0051): DSR 0.987 / 0.972 / 0.948 / **0.901** / 0.853 / 0.795 at N 25 / 50 / 100 / 250 / 500 / 1000 → stays ≥ 0.95 only up
  to N = 96 searches. Per trade (secondary): ≥ 0.95 only up to N = 40.
- V_emp (0.0605): DSR 0.000 at every N.
**Verdict by the registered rule: FAIL** (at N = 100 the lower of the two DSRs is 0.000).
Defect in the registered V_emp, stated after the run and not used to change the verdict: the trial set included the three
FLIPPED-direction 1R/2.0 replays (Sharpe −0.44 to −0.49, mirror images of real trials), so most of the spread is built-in signal, not
search noise. Read after the run: without the flips V = 0.033; the 23 PBO exits alone V = 0.013. Even V = 0.013 puts SR0 above the
candidate's +0.286 at N = 250, so any empirical V gives a FAIL. Only the friendliest assumption, V_null (searches independent, no
edge in any of them), saves the edge, and only up to ~96 searches. Our count is ~250.
Reading: the backtest +0.3 R a flag is NOT significant once the search that found it is counted. The gap filter may still be real.
It was picked on 2010-22, then held on 2023-26 (+0.29 R, t 1.8) and in the walk-forward (20/20 shuffles), but that hold-out had been
seen by earlier flag work. Consequence, per the rule fixed above: only forward data decides (wf_gap paper, arm D dry, the journal),
and track A's journal is read against ZERO edge, not +0.3 R.
