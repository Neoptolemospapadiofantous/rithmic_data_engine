# 2026-11-02 — Momentum strategies that need an execution layer (pre-registration)

Goal (25K prop account paid as fast as possible, NQ only): test the four things edge_lab cannot express — resting stop
orders that fill AT a price, pyramiding, several trades a day with a daily stop, trailing on structure — on the only
family that works on NQ ("go WITH the morning move"). Written BEFORE any run. Scratch simulator (C++, not in the repo)
on the 1-minute cache `data/edge_lab/cache/NQ.bin` with `src/research/bars.hpp` day facts (atr, gap, rollwin).

## Shared definitions
- `open` = 09:30 bar open; at decision minute T: `px` = open of the T bar, `hod/lod` = RTH high/low before T,
  path `eff = |px−open| / max(hod−lod, 1)`.
- **Pair** (10:00, = live `pd_source both`): gap side (!rollwin, |gap| ≥ 0.1 ATR, px on the gap side of the open) else
  45-minute momentum side (er(1,45) ≥ 0.3, px with VWAP and the open); eff ≥ 0.55; market at the 10:00 open.
- **Cascade**: |px−open| > 0.25 ATR at 09:50, else > 0.3 ATR at 10:30 / 11:00 / 11:30, that way (fixed so_cascade middle).
- **Gap retest**: !rollwin, |gap| ≥ 0.1 ATR; 5-min decisions 09:45–14:00: the last completed 5-min bar traded back to
  the 09:30–09:44 range edge on the gap side and closed beyond it → gap side at the next 5-min open.
- Stop 0.25 ATR from the fill unless stated; flat 15:55; one position at a time.
- 1-minute bars: on the entry bar the stop is checked before the target (conservative); a resting stop fills at
  max(level, bar open) (gap-through).

## Cost (today's model) and units
Points scaled to today's ATR (gross / ATR_day × 307). Per unit round trip 0.91 + 0.45 + k × 307, k = 0.010 if the entry
is in 09:59–10:01, else 0.002; +0.5 pt per stop-order entry and per unit exiting on a stop (incl. break-even and trail
stops). A pyramid trade is the SUM of its units.

## Tests (variants counted: 23 + 4 references = 27)
- **I1 resting OCO stops** (8): placement P ∈ {09:50, 09:55}, only if eff(P) ≥ 0.55; buy stop at hod(P)+1 tick and sell
  stop at lod(P)−1 tick, live until 10:30; side ∈ {both (OCO), move side only (sign(px−open))}; target ∈ {1R, 2R}.
- **I2 pyramid** (3): base ∈ {pair 1R, pair 2R, cascade 2R}; add 1 unit with a stop order at +0.5R, both stops to
  break-even from the next bar, both exit at the base target / stop / 15:55.
- **I3 several entries a day** (4): pair (2R) at 10:00, then the cascade's 10:30/11:00/11:30 checks, then the gap retest
  (to 14:00), each family at most once, only when flat; stop trading for the day once realised ≤ −dR, d ∈ {1, 2}; profit
  lock ∈ {none, stop once realised ≥ +2R} (R = 0.25 ATR).
- **I4 structure trail** (8): base ∈ {pair, cascade}; no target; at each completed 5-min bar the stop moves (only in
  favour) to the low (long) / high (short) of {the last completed 5-min bar, the last 3 completed 5-min bars} ∓ 1 tick;
  start ∈ {at entry, once +1R was reached}.
- References (not candidates): pair 1R, pair 2R, cascade 2R, gap retest 2R.

## Method and pass bar
- Walk-forward 2011-07 → 2024-12 inside each idea: each month trades the variant with the best net over the previous 12
  months (none positive → stand aside). Stats: trades/yr, WR, net pts today, PF, t, years positive.
- Controls on the walk-forward trades, 200 seeds: random direction (same entry bar/price and management, random side)
  and other day (same entry minute, side and management on a random ok day within ±40 sessions). Pass = real beats ≥ 95 %
  of seeds on both.
- Holdout 2025-01 → today (walk-forward continued), looked at once; fails only on t < −1.
- An idea PASSES with WF net > 0, t ≥ 2, ≥ 70 % of years positive, both controls ≥ 95 %, holdout not failed.
- MBO 2023-03 → 2026-03: measured fill of the I1 stop entries (stop-market: worst of level and the touch after the
  trigger) vs the 0.5-pt assumption.
- THE REAL TEST (information, any idea that is not clearly negative): the 25K account ($1,500 target, $1,000 EOD
  trailing, $600 DLL, ≤ 10 MNQ; funded payout every 5 days, 35 % consistency) with scratch `passers.py`'s run/chain1/rep,
  2020-01 → 2026-10, vs the current plan (median first payout 2.1 months, 64 % paid ≤ 3 months, eval blow-up 61 %,
  $2,408/yr). Sizes tried: eval 4 / funded 2 and eval 2 / funded 1 MNQ per unit (pyramids ≤ 5 per unit).

## Results
(appended after the runs — tests unchanged)
Run 2026-11-02, scratch `execmom.cpp` (pair rebuilt exactly: 358/358 dates and sides vs inputs_20261101 pdm_*_hw). Walk-forward
2011-07 → 2024-12, net pts/trade at today's ATR and cost; controls 200 seeds (random direction / other day).

| idea | trades/yr | WR | net | PF | t | yrs + | ctrl dir / day | holdout 2025+ | verdict |
|---|---|---|---|---|---|---|---|---|---|
| I1 resting OCO stops | 84 | 42 % | +5.95 | 1.13 | 1.96 | 9/14 | 100 / 100 % | 117, +4.56, t 0.55 | FAIL (t < 2, 64 % yrs) |
| I2 pyramid +0.5R, BE | 104 | 25 % | +10.98 | 1.25 | 3.25 | 12/14 | 100 / 100 % | 189, −4.00, t −0.50 | PASS by the letter (holdout t > −1) |
| I3 several a day + day stop | 191 | 40 % | +2.36 | 1.05 | 1.19 | 8/14 | 94.5 / 98 % | 293, +2.24, t 0.39 | FAIL |
| I4 5-min structure trail | 113 | 51 % | +6.97 | 1.22 | 3.29 | 11/14 | 100 / 100 % | 213, +6.55, t 1.19 | PASS by the letter |
| ref pair 1R | 52 | 62 % | +13.81 | 1.46 | 4.97 | 12/14 | 100 / 100 % | 83, +13.30, t 1.65 | — |
| ref cascade 2R | 148 | 42 % | +9.50 | 1.22 | 4.09 | 12/14 | 100 / 100 % | 213, +7.70 | — |
| ref gap retest 2R | 98 | 44 % | +10.47 | 1.25 | 3.70 | 11/14 | 100 / 100 % | 132, +2.28 | — |

Every execution layer is WORSE than its plain base: I2 picks the cascade pyramid (+10.98 vs +9.50 plain) but loses in the
holdout; I4's trail beats nothing (+6.97 vs cascade +9.50; pair trail-after-1R +13.2 ≈ pair 1R); I1 entering on the
range-break stop earns less than waiting for 10:00 (+5.95 vs +13.8).

MBO fill check (I1 stop entries 2023-03 → 2026-03, 520 fills, stop-market = worst of level and touch after the trigger):
09:59–10:01 fills +2.82 pts (med +1.25, p90 +7.0) vs the 3.57 charged; other minutes +1.07 (med +0.50, p90 +3.0) vs 1.11
charged — the cost model holds.

25K account (passers.py run/chain1/rep, 2020-01 → 2026-10): current plan median first payout 2.1 mo, 64 % ≤ 3 mo, blow-up
61 %, $2,408/yr (same plan with this simulator's own pair stream in funded: 2.4 mo, $2,238). Best of this file: I3 in the
eval → plan funded 2.7 mo / 55 % / 69 % / $1,764; plan eval → I3 funded 1: 3.0 mo; alone: I1 4.2 mo (5/2), I3 4.0, I2 6.3,
I4 9.9; added to the plan's eval on its empty days: 2.1–2.2 mo, no gain. Plain references alone: gap retest 5/2 2.7 mo,
cascade 5/2 3.1 mo. NOTHING BEATS THE PLAN'S SPEED.
