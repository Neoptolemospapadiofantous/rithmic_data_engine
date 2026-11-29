# Lucid Pro 50K evaluation: the book that passes most often and fastest (pre-registered 2026-11-29, before any run)

Founder: "the thing is that we want to pass the evals thats it" → "fast then run our high pnl low drawdown strategy".

## Why
The evaluation trades only the 1-minute NY flags at 2 NQ: ~15 % win rate, 2024-26 average win ~175 pts / loss ~19 pts, so it passes
when a winner comes before ~2-3 losers (about 4 in 10 evaluations). The funded book is settled (the 2026-11-29 plan). Does adding a
steadier trade to the EVALUATION — the 10:00 hold (~67 % of signal days green), the gap retest, the cascade — pass more evaluations, or
faster, despite the $1,200 daily limit?

## Measure — pass rate per evaluation, not payouts
An evaluation starts at every session S in 2021-11-26 → 2025-11-05 (945 starts; eras 2021-23 / 2024-25) and runs, with no time limit,
until PASS (closed result ≥ +$3,000) or FAIL (closed result ≤ the floor). Rules exactly as `pass_big_fund_small.py`'s evaluation
branch: floor starts at −$2,000, after each day rises to max(floor, min(result − $2,000, +$100)); a day stops at −$1,200 (the daily
limit, hit by a closed trade); PASS checked after each trade. Within a day, trades are taken in order of entry time (flags: their
entry minute; the others: edge_lab entry_epoch) and their closed P&L is applied in that order — an approximation (a trade's open loss
before its exit is not modelled, as in the earlier tests).

## Trades and costs (1 tick slip, the S1 setting the MBO check confirmed honest)
- FLAGS: `out/flags_abkcfg_trades_filled.csv` at 2 NQ ($40/pt): pts − 0.25 − 0.25 − (0.25 on a stop exit).
- HOLD (10:00 momentum hold), GAP (gap retest), CASC (strong-open cascade): edge_lab walk-forward trades (the lists of
  `pass_big_fund_small` / `lucid_add_legs`): gross pts − 0.25 − 0.50, sized to a fixed dollar risk at the stop: MNQ = round(risk ÷
  (stop_pts × $2)), 1-40.

## Books
- E0 flags only (the plan)
- E1 + HOLD at $600 risk · E2 + GAP at $600 · E3 + HOLD $600 + GAP $600 · E4 + HOLD $600 + GAP $600 + CASC $600 · E5 + HOLD $300 + GAP $300

## A book passes when ALL hold
1. Pass rate (main starts) beats E0 by ≥ 5 points.
2. Pass rate not below E0 by more than 3 points in either era.
3. Median sessions to pass (passing evaluations) not more than 5 sessions slower than E0.
VERDICT: PASS (books …) if any passes, else FAIL. A pass changes the evaluation only on the founder's word.

## Printed without a verdict
Per book: pass rate, fail rate, still open at the end of data, median / 75th percentile sessions to pass, evaluations needed per pass
(1 ÷ pass rate) and the cost per pass at $50 / $103.20, share of failures that came from the daily limit, the 2020-21 unseen starts.

Program research/programs/lucid_eval_pass.py → out/lucid_eval_pass.txt. One run.
