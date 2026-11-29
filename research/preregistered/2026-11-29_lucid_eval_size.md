# Lucid Pro 50K evaluation: 2 NQ, 1 NQ, or a size that fits the daily limit (pre-registered 2026-11-29, before any run)

Founder: "yes test 1 NQ vs 2 NQ." (after the 2026-11-29 audit: flag stops have grown — mean 26 pts in 2026 — and 30 % of 2026 flags
have a stop larger than the $1,200 daily limit at 2 NQ.)

## Seen before the run (stated so it can be discounted)
Pass rate by start year, modelled, 2 NQ · 1 NQ: 2021 52 · 59 %, 2022 49 · 45, 2023 33 · 30, 2024 49 · 57, 2025 38 · 32, 2026 32 · 36
(audit re-check, this evening). The 2021-25 average at 2 NQ is 43 % (`lucid_eval_pass`). Variants C, D and E below have not been looked at;
neither has the pessimistic fill for any variant except the audit's 2 NQ bound (≈ 21-22 % for 2025-26 starts).

## Evaluation and data
As `2026-11-29_lucid_eval_pass.md`: flags only (`out/flags_abkcfg_trades_filled.csv`), 1 tick slip, target +$3,000, floor −$2,000
trailing the end-of-day result and locking at +$100, daily limit $1,200, no time limit, one evaluation per start.

## Sizes
- A  2 NQ every flag (the plan).  B  1 NQ every flag.
- C  2 NQ when the flag's stop distance ≤ 30 pts (its loss at 2 NQ fits the daily limit), else 1 NQ.
- D  fixed risk: MNQ = round($750 ÷ (stop pts × $2)), between 5 and 20 MNQ (2 NQ when the stop is ≤ ~19 pts, smaller above).
- E  2 NQ, and SKIP a flag whose stop distance > 30 pts.

## Two fills
- MODELLED: closed results in order; a day ends when its closed loss reaches $1,200 (as every earlier test).
- PESSIMISTIC: a trade whose loss at its stop (stop pts × $ per point) is larger than the day's remaining room ($1,200 + the day's
  result so far) is booked as a loss of that remaining room and ends the day, whatever it did in the list (the account is assumed
  stopped by the daily limit before the trade could win). The truth lies between the two.

## Starts
MAIN 2021-11-26 → 2025-11-05 (comparable with the earlier tests) · RECENT 2025-01-02 → 2026-09-30 (today's stop sizes; needs ≥ 25
sessions of data after the start). Starts are every session and overlap heavily: RECENT is roughly 4-6 independent windows.

## A size beats the plan (A) when ALL hold
1. RECENT pass rate ≥ A + 3 points under MODELLED and under PESSIMISTIC.
2. MAIN pass rate (MODELLED) not below A by more than 3 points.
3. Median sessions to pass (RECENT, MODELLED) not more than 5 sessions slower than A.
VERDICT: PASS (sizes …) if any size beats A, else FAIL. Given the small independent sample, a pass is a recommendation, not proof.

## Printed without a verdict
Per size and start set: pass rate under both fills, median / p75 sessions to pass, evaluations per pass, share of flags traded at
reduced size or skipped, pass rate by start year under both fills.

Program research/programs/lucid_eval_size.py → out/lucid_eval_size.txt. One run.
