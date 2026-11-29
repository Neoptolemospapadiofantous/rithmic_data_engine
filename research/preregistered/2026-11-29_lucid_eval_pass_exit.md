# Lucid Pro 50K evaluation: exit at the pass, and a trail (pre-registered 2026-11-29, before any run)

Founder: "on the flag since we are going with heavy and also we only want 75 points shouldnt a trail be good".

## Why
The evaluation needs +$3,000 = 75 points at 2 NQ. Every test so far books a flag by its LIST result (target 2 × pole, stop, or 15:55) and
passes the evaluation only when a CLOSED result reaches the target. A flag that runs +80 points and then falls back to its stop is a
loss in the list, yet the account would have passed if the trade had been closed when the open profit reached what was needed. Trails
on the flags failed before (2026-10 / 2026-11-27) because they cut the 150-point winners — which the evaluation does not need.

## Method — each flag replayed minute by minute
Flags: `out/flags_abkcfg_trades_filled.csv` with the adopted skip (stop distance > 30 pts not taken), 2 NQ ($40 a point). Bars:
`edge_lab_filled/cache/NQ.csv`, from the flag's entry minute to 15:55. Inside a bar the price path is open → low → high → close on an up
bar and open → high → low → close on a down bar (the replay binary's convention). Costs: 0.25 pt + 1 tick on the entry; 1 more tick on any
stop-type exit (stop, trail, daily-limit liquidation); none on a limit exit (target, pass-exit).
The account is checked INSIDE the trade: the day ends, liquidated, the moment day result + open result reaches −$1,200 (exact at bar
resolution — this replaces the "modelled / pessimistic" pair of `2026-11-29_lucid_eval_size`).
PARITY first: the plain rule replayed this way must reproduce the list — same exit reason on ≥ 95 % of the flags since 2021-11 and mean
points within 0.5 — or the run is INVALID and prints only the parity table.

## Exits
- A  the plan: target 2 × pole, stop, 15:55; passes when a closed result reaches +$3,000.
- B  pass-exit: as A, plus a limit order where balance + open result = +$3,000 (the trade is closed and the evaluation passed).
- T1 B + stop to the entry once the trade is +30 points ahead.
- T2 B + a trailing stop 30 points behind the best price once the trade is +30 points ahead.
- T3 B + a trailing stop 1 R (the flag's own stop distance) behind the best price once +1 R ahead.

## Starts
MAIN 2021-11-26 → 2025-11-05 · RECENT 2025-01-02 → 2026-09-30 (every session; RECENT ≈ 4-6 independent windows).

## An exit beats the plan (A) when ALL hold
1. Pass rate ≥ A + 3 points on MAIN and on RECENT.
2. Median sessions to pass not more than 5 slower than A on MAIN.
VERDICT: PASS (exits …) if any exit beats A, else FAIL. Adopted only on the founder's word.

## Printed without a verdict
Parity table. Per exit and start set: pass rate, median / p75 sessions to pass, evaluations per pass, share of evaluations ended by a
daily-limit liquidation inside a trade. How many flags reach +75 points open before their final exit, by final reason. Pass rate by
start year.

Program research/programs/lucid_eval_pass_exit.py → out/lucid_eval_pass_exit.txt. One run.
