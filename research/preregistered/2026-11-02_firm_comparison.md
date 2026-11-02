# 2026-11-02 — Which Rithmic prop firm / account pays our NQ bot fastest? (founder: "which firm gets us paid fastest")

Written BEFORE any product is simulated (only the founder's-firm baseline was re-run, to check the machinery reproduces it:
median 2.1 mo, 64 % ≤ 3 mo, $2,408/yr — it does, exactly).

## Universe
Apex is EXCLUDED on the founder's instruction (2026-11-02: "we can't use it").
Firms that (a) offer Rithmic, (b) allow automated trading, (c) allow NQ/MNQ — rules gathered from the firms' own pages where possible
(source + date per rule; unverified rules marked). Every account size and every instant-funded/direct product they sell. Topstep
(TopstepX only) and Vest (own perps venue, not CME/Rithmic) are out. Cross-firm accounts must trade the same direction (same trades).

## Trades (fixed — nothing about the strategy is searched)
The founder's current plan: evaluation = 10:00 pair (path_dir) + opening drive (cascade 3R) + weak-day hold, one position at a time;
funded = the 10:00 pair only. Judged on the ENGINE's replayed trades (scratchpad e2e_eval.csv / e2e_funded.csv, 2020-01 → 2026-10,
scaled to ATR 307, 3.5 pts round-trip cost) — the same data as the baseline. Selection uses the RESEARCH twins of the same legs over
2011-2019 (pdm_mom/pdm_gap at 1R, soc_r3, wdl_fixed walk-forward trades, same scaling and cost).

## Simulator
Generic version of passers.py `run()`/`chain1()`: per product the eval target, drawdown type (EOD trailing / intraday trailing /
static) and size, where the trail locks, DLL (stops the day, or fails the account where the firm says so), eval consistency, min
days, contract cap; funded drawdown, payout gate (min days / winning days / cycle consistency / buffer / fraction withdrawable /
min and cap per payout), profit split tiers, eval price (current discount where one is standard), monthly re-bill for subscription
evals, activation fee. Re-buy after every failure until the 12-month horizon ends (baseline convention). Intraday trailing uses the
trade's MFE where known (research); the engine has no MFE, so a winner's MFE = its exit and a loser's = 0 (optimistic — flagged).

## Size grid (pre-declared) and selection rule
Eval: e ∈ {2, 3, 4, 5, 6} MNQ per leg (all three legs the same) at 25K; funded pair f ∈ {1, 2, 3} MNQ at 25K. Bigger accounts
scale both by m = 2 (50K), 3 (100K), 4.5 (150K), rounded, then capped at the product's max contracts (1 NQ = 10 MNQ).
Instant/direct products: funded grid only. 15 cells per product (3 for instant).
**Choose** per product the cell with the highest share of 2011-2019 start dates paid within 3 months (63 sessions); cells within
2 percentage points of the best are tied and the tie goes to the higher net $/yr after fees and splits. **Judge** that one cell on
2020-01 → 2025-10 start dates (engine trades): median first payout (days, months), % paid ≤ 1/2/3/6 months, eval blow-up per attempt
(share of single evaluations that fail within 12 months), fees spent until the first payout (paid starts), net $/yr after fees and
splits. **Rank** products on the judged median first payout, then net $/yr. Results go in research/README.md by the session owner.

## What would change the answer
If no product beats the baseline's judged median (2.1 mo) AND its net/yr, the answer is "stay"; a product that wins only on the
in-sample selection years but not on 2020-26 does not count.
