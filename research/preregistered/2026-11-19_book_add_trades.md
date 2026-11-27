# Adding the audit's other KEEP trades to the hand book (pre-registered 2026-11-19)

Founder: "what can we improve or what can we add" → "yes" to (1) gap retest NQ + ES, gap breakout, ES cascade added to the
book through the same Lucid Pro simulation, (2) same-day loss overlap, (3) pads only if 1 and 2 hold.

## Inputs
- Flags + 10:00 trade + the account model: research/programs/hand_prop_firms.py (verified Lucid Pro 50K tuple, closes at a
  5th payout, 5 accounts, one evaluation a week, pessimistic bound = every trade first runs to its stop), sessions 2020-01 → 2026-11-18.
- Cascade + weak-day long: the abk_monthly.py builders on the hole-filled cache (as the 2026-11-19 "faster payouts" row).
- New legs: walk-forward trade lists of the hole-filled readiness run
  (databento_20261110/edge_lab_filled/out_filled/reports/<leg>__full.wf_trades.csv): gap_or_retest, es_gap_or_retest,
  gap_breakout, es_cascade. Gross points − $2.32 a micro; MNQ $2/pt, MES $5/pt; risk for the bound = stop_pts.
  Lists end 2026-11-05 (gap_breakout 2026-04-30): later days carry no trade for that leg (understates it).

## Books (evaluation size → funded size; flags $130 → $65, 10:00 $600 → $300 in every book)
- REF0 flags + 10:00.
- REF1 REF0 + cascade 2 → 1 MNQ + weak-day long 1 → 0.5 MNQ (must reproduce 106 sessions / +$25.2k).
- A  REF1 + gap retest NQ 2 → 1 MNQ.
- B  A + gap retest ES 2 → 1 MES.
- C  B + gap breakout 2 → 1 MNQ + ES cascade 2 → 1 MES.
- D  REF0 + gap retest NQ 2 → 1 MNQ (the retest on its own).

## Step 1 — pass (vs REF1; 150 staggered 252-session starts + the full run)
Median first payout lower, "no payout in a year" not more than 2 points higher, AND net $/yr higher in BOTH 2020-23 and 2024-26.
## Step 2 — overlap (reported, with one gate)
Daily-P&L correlation of every pair of legs since 2020; share of shared trading days on which both lose; the book's worst day and
deepest own-account drawdown. Gate: a book whose worst day at funded size exceeds $1,200 (the daily limit) is flagged, not adopted.
## Step 3
Pads on /flags only for legs in a book that passes step 1 and is not flagged in step 2 — and only after the founder says so.
