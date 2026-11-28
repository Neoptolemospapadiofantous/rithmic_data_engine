# The funded book's drawdown — a stop on the weak-day long, or fewer legs (pre-registered 2026-11-28, before any run)

Founder 2026-11-28: "do 1 and 2" (1 = the funded account's drawdown: with all four legs the funded account was lost in 29 % of starts,
the worst 2020-26 drawdown ≈ $4,600 per micro-set against the $2,000 room; the weak-day long has no stop, worst day −$2,146 a micro).
Known before: every stop / dip / early exit LOWERED the weak-day long's edge per trade (2026-10-11 intraday search, ledger S1); the
question here is the account, not the trade.

## Plan and engine
`research/programs/prop_pipeline.py` (Lucid Pro 50K, proved rules; funded daily loss limit $1,200 applied to the day's closed $).
Evaluation: the NY flags at 2 NQ (eval_usd_per_pt 40), unchanged in every arm. Funded book (micros): BASE = the plan, flags 1 · 10:00 hold 2 ·
cascade 1 · weak-day long 1. Frozen lists (`lists(live=False)`), 1 tick slippage as prop_pipeline. Fee $103.20, no money limit, 12 months
per start, payouts continue to the 5th. Starts every session: UNSEEN 2020-01-02 → 2021-11-25 and SEEN 2021-11-26 → 2025-11-05 (as
2026-11-27_hold_double_size).

## Arms (only the funded book changes)
- S1 weak-day long with a stop 0.5 × ATR (the list's own ATR) below the 09:30 entry
- S2 weak-day long with a stop 1.0 × ATR
  (re-walk on the 1-minute bars of edge_lab_filled/cache/NQ.csv from the entry bar: a bar that OPENS at or past the stop fills at its open,
  else a bar whose low reaches it fills at the stop; costs as the leg's other trades; trades not stopped keep the list's own result)
- X1 no weak-day long
- X2 no weak-day long and no cascade (flags 1 + hold 2)

## Measured per start set
funded accounts lost (breaches) per start · first cash ≤ 3 / ≤ 6 months · never paid · median months · evaluations bought · 12-month net ·
share of starts below zero. The pipeline is copied once with a breach counter added; it must reproduce prop_pipeline.run_pipeline's first /
net / evaluations exactly for BASE (checked and printed, else the run stops).

## Verdict per arm (both start sets)
PASS needs, on UNSEEN and on SEEN: breaches per start below BASE; first cash ≤ 6 months ≥ BASE − 2 points; 12-month net ≥ BASE.
A PASS is a candidate for the plan (founder's decision), not a change. VERDICT line lists the passing arms.
Printed without a verdict: the funded book's own 2020-26 daily series per arm — $ a year, worst day, worst closed drawdown.

Program research/programs/funded_book_drawdown.py → out/funded_book_drawdown.txt. One run.
