# Sniper evaluation trade — the good-day pass re-tested on Lucid Pro 50K (2026-11-29)

Founder 2026-11-29: "I wanna find a sniper trade which either gets us to funded or close".

## Question
Does the 2026-10-21 good-day pass (research/programs/pass_good_day.cpp, out/pass_good_day.txt: 10:30, straight morning
>= 70 % of the range and moved >= 0.5 ATR, with the move since 09:30, 1 NQ, day stop −$750, held to +$3,000 / the day stop /
the floor / 15:55 → PASS 62 %) still hold on data it never saw, against its own coin-flip control, under Lucid Pro 50K rules?

## Fixed before the run
- FROZEN RULE: 10:30 · G2 (path >= 0.70 and |move| >= 0.5 ATR) · direction = move since 09:30 · 1 NQ · day stop −$750.
- Account: Lucid Pro 50K evaluation — +$3,000 target, $2,000 end-of-day trailing floor locking at +$100, touching the floor
  intraday counts as a fail (conservative), daily loss limit $1,200 (the day stop is inside it), no consistency rule in the
  evaluation. Fee $103.20 per evaluation.
- Data: refreshed NQ cache (edge_lab_live, bars to 2026-11-27). Starts every trading day 2014-01 → the last start with a full
  60-trading-day window; at most 60 trading days per evaluation. Points scaled to today's ATR as in the original; cost 1.5 pts / NQ.
- Eras: 2014-19 · 2020-24 · LATER (starts 2025-11 →; the October test ended its starts at 2025-10-31 and its data at 2026-10-16).
- Control: the same G2 days with the direction by coin flip, mean of 20 seeds.
- Sensitivity: points at ATR 200 instead of today's.

## PASS (all must hold, frozen rule only)
1. PASS >= 50 % over all starts.
2. Beats the G2 coin-flip control by >= 10 points.
3. PASS >= 50 % in each era (2014-19, 2020-24, LATER).
4. PASS >= 45 % at ATR 200.

Other cells (10:00 / 11:00, day stops −$1,200 / −$1,000 / −$500, 2 NQ, G1) are printed for context only and carry no verdict.
Research only; nothing here changes a live or dry config.
