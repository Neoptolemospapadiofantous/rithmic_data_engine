# Pre-registration — QUIET 10:00-10:30, THEN MEAN REVERSION (NQ), written 2026-11-02 BEFORE any trade result

Founder: "check to see if we don't get any movement after 10-10:30 — try a mean reverse strategy."

Fades have failed unconditionally and on realised range days (README: ORB fades, VWAP/band fades, ib_fade, rd_range /
rd_vwap / range_day_fade, quiet_1135_*, quiet_pm_break, pr_qib_fade). New here: condition on the 10:00-10:30 half hour
having NO movement — the days the momentum book (10:00 path × direction pair, cascade) does not trade — and only then fade.

Notation (all known at 10:30): H / L = high / low of the 10:00-10:29 bars (`whi/wlo(10,0,10,30)`), M = (H + L) / 2, ATR =
edge_lab's (14 prior RTH ranges). Thresholds below were fixed from the 2010-18 distribution only (33rd percentile, rounded),
before any trade was simulated: |10:30 − 10:00| 33 % = 0.083 ATR, (H − L) 33 % = 0.276 ATR.

| quiet definition | rule | share of days |
|---|---|---|
| Q1 flat | \|open(10:30) − open(10:00)\| < 0.08 ATR | ~33 % |
| Q2 tight | H − L < 0.28 ATR | ~33 % |
| Q3 no setup | 10:00 path eff = \|open(10:00) − open\| / (09:30-09:59 range) < 0.55 (the 10:00 pair cannot fire — a superset of "did not fire") AND \|open(09:50) − open\| ≤ 0.25 ATR AND \|open(10:30) − open\| ≤ 0.30 ATR (cascade middle thresholds not fired by 10:30) | ~39 % |

## Step 1 — description (no trades), 10:30-15:55, Q1 / Q2 / Q3 / their complements / all days, 2010-07 → 2024-12

realised range ÷ ATR; max |close − VWAP| ÷ ATR; after the first touch of VWAP ± 1 SD / ± 2 SD (RTH VWAP, 10:30-15:00): share
that returns to VWAP before 15:55 vs share that extends a further 0.25 ATR first; after the first poke beyond H / L: share
back to M before a further 0.25 ATR extension; after the first 5-min close beyond H / L: share reaching a further 0.25 ATR
beyond the edge before M, and the mean signed move (break direction) from that close to 15:55 ÷ ATR. Quiet mornings are
"range days" only if the return shares are clearly higher AND the break continuation clearly lower than on all days.

## Step 2 — trades (27 variants, 4 ids, sealed at 2024-12-31), research/ideas/qm_*.json

Next-bar-open entry (edge_lab), 5-min scan 10:35-14:30, flat 15:55, ES as second market. q ∈ {1, 2, 3} picks Q1 / Q2 / Q3.
"Poke" = a completed 5-min bar trades beyond H (L) and closes back inside, still above (below) M → fade it. Stop = 0.03 ATR
beyond that bar's extreme, at least 0.05 ATR.

| id | rule | grid | n |
|---|---|---|---|
| qm_edge_fade | poke of H / L → fade, ≤ 2 trades/day | q × target {M, 1R} × window {10:35-14:30, skip 11:30-13:30} | 12 |
| qm_band_fade | 5-min bar trades beyond VWAP ± m SD and closes back inside → fade to VWAP, stop as poke, ≤ 2/day | q × m {1, 2} | 6 |
| qm_k_fade | the poke fade with a fixed 0.15 ATR stop, target M, ≤ 2/day | q | 3 |
| qm_edge_break (CONTROL, the opposite side) | first 5-min close beyond H / L → WITH it, stop 0.15 ATR, 1 trade/day | q × rr {1, 2} | 6 |

## Pass bar

docs/readiness_standard.md v2 on the full-history walk-forward (`edge_lab run --trades`, `to` removed), scored with
research/programs/readiness.cpp at today's cost model; RESEARCH-READY = no FAIL in R1-R9; holdout 2025-01 → judged once.
MR vs breakout: whichever side has the higher walk-forward expectancy, and only if it beats random direction. Anything
RESEARCH-READY (or failing only R9 with t ≥ 2.5) goes through the 25K account test (passers.py machinery): on the plan's
empty days in the eval, and next to the gap retest in the funded phase, vs baseline median first payout 1.6 mo, 83 % ≤ 3 mo,
$2,655/yr. No re-tuning after the run.

## Results (appended 2026-11-02 after the run; nothing re-tuned)

Step 1 (2010-07 → 2024-12, 3,501 days; scratchpad quietmr/step1.py): quiet mornings are only MILDLY rangier. Rest-of-day
range 0.68-0.77 ATR vs 0.82 all days (still most of a normal day); first ±1 SD touch returns to VWAP before +0.25 ATR more
66-70 % vs 57 %; ±2 SD 55-59 % vs 51 %; first poke of H/L back to M 57-65 % vs 54 % (partly mechanical: a tight range puts M
closer); first 5-min close beyond H/L reaches +0.25 ATR before M 43-48 % vs 52 %, and its signed move to 15:55 ≈ 0 ATR on
every set (all days +0.008, Q3 −0.002). Same in both eras.

Step 2 (v2 scorecard, walk-forward 2011-07 → 2024-12, today's cost at ATR 307, 1 contract-equivalent pts):

| id | n | /yr | WR | net pts | PF | t | years + | holdout 2025+ | v2 |
|---|---|---|---|---|---|---|---|---|---|
| qm_edge_fade | 703 | 52 | 50 % | −1.5 | 0.91 | −1.1 | 3/8 | 157, −0.4/tr, PF 0.97 | NOT READY (R1-R5, R7, R9 FAIL) |
| qm_band_fade | 836 | 62 | 43 % | −1.5 | 0.91 | −1.1 | 4/8 | 126, −7.6/tr, PF 0.62 | NOT READY (all R1-R9 FAIL) |
| qm_k_fade | 440 | 33 | 61 % | −2.1 | 0.88 | −1.2 | 3/6 | 184, +0.5/tr, PF 1.03 | NOT READY |
| qm_edge_break (control) | 790 | 59 | 40 % | +0.7 | 1.02 | +0.3 | 8/14 | 86, −7.7/tr, PF 0.71 | NOT READY (R2-R9 FAIL) |

No variant of any fade nets > 0 at edge_lab's screen cost (best qm_edge_fade g=1 q=1 w=1 −0.09 pts/trade, t −0.16); fades
beat random direction in 50-74 % of seeds (need 95 %). The breakout control is marginally better but also no edge. Verdict:
quiet 10:00-10:30 mornings are not tradeable range days — stand aside stays the rule. 25K test not run (nothing ready or
near: best t 0.3).
