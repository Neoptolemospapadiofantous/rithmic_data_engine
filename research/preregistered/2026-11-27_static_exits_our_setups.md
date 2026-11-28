# Static stop and target on OUR setups (pre-registered 2026-11-27, before any run)

Founder: "can we test the static trades into our set ups" — the video's exit model (fixed stop, fixed target, never break-even) on the
entries that have an edge here, and its effect on the Lucid Pro 50K evaluation.
Known before the run: the video's own entries fail (2026-11-27_video_session_open_revert); close targets on flags lose (flag exit grids);
no exit beat the base on the cascade. Expected: FAIL on the trade level; the evaluation result is open.

## Data
Frozen trade lists (end 2026-11-05, prop_pipeline.lists(live=False)): flags (NY, deployed config), hold (10:00 momentum), cascade, weak day,
gap retest. Same entries — date, time, side; entry price = the list's (flags) or the open of the entry bar (edge_lab lists, verified).
Exits re-simulated on the hole-filled NQ 1-minute cache. ATR = mean RTH range of the 14 sessions before.
Cost per trade: $5 (0.25 pt) + 1 tick on the entry + 1 tick on a stop or time exit (targets are limits). Baseline (own exits): the
prop_pipeline net (0.25 + 1 tick entry + 1 tick on stop exits for flags; 0.25 + 2 ticks for the others).

## Static exits — 9 cells a leg
Stop f × ATR (0.05 / 0.10 / 0.20, tick-rounded, min 1 pt) × target 1 R / 2 R / none (flat 15:55). Stop checked before the target inside a bar.
No break-even, no trail. One position at a time inside a leg (a trade whose entry falls before the previous static exit is skipped, counted).
Flags enter inside their bar: on the entry bar only its CLOSE counts (stopped / target when the close is past the level), every later bar
in full. Sensitivity printed: the entry bar's whole adverse range counts for the stop.
PRIMARY cell: stop 0.10 ATR, 2 R.

## Part 1 — trade level (per leg)
Unit: net points ÷ ATR (so 2010 and 2026 weigh the same). Printed: trades, win %, mean (% of ATR) and t for 2010-19, 2020-26 and all, net pts a trade 2020-26.
STATIC BETTER for a leg needs: primary mean > 0 in 2010-19 and in 2020-26, and its t (all years) above the baseline's t.

## Part 2 — Lucid Pro 50K evaluation on static flags (prop_pipeline.run_pipeline)
As pass_big_fund_small: starts every session 2021-11-26 → 2025-11-05, $300 budget, stop at the first payout, 12 months, funded book B = all four
legs at 1 MNQ each with their OWN exits (unchanged). Baseline evaluation: flags with their own exits at 2 NQ.
Static evaluation: static flags sized to a fixed risk Q a trade: micros = floor(Q ÷ (stop points × $2)), min 1, max 40 (4 NQ).
12 cells = Q $500 / $1,000 × stop 0.05 / 0.10 / 0.20 ATR × 1 R / 2 R. PRIMARY: Q $1,000, stop 0.10 ATR, 2 R.
Fee $50 (verdict) and $103.20 (printed).
PASS needs: primary paid within 6 months ≥ baseline + 5 points AND mean 12-month net above the baseline's. Another cell doing so is a lead.
Printed, no verdict: the funded book with every leg on its primary static exit (1 MNQ each) behind the baseline evaluation.

Program research/programs/static_exits_our_setups.py → out/static_exits_our_setups.txt. One run. No rule changes after.
