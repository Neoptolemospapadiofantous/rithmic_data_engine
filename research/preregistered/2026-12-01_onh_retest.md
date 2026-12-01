# First-hour break of the overnight high / low, then a retest that holds (pre-registered 2026-12-01, before any run)

Founder 2026-12-01: "check this live" (onlypropfirms.com course "The 2-Hour Trading Day") → "yes" to adding its one concrete rule to the
to-do list and testing it. Source: Patrick Wieland, "Funded Futures" chapter 10 — mark the overnight / pre-market high and low; in the
first hour wait for a break on strong volume; enter on the pullback to the broken level when it holds; stop just below the pullback low;
longs only above VWAP, shorts only below; at least 2:1. The book gives no statistics.

Nearest earlier test: `bb_on` (2026-10-17_break_box.md, break → pause candle → go at the overnight level): FAIL on both sides (+2.87 pts,
controls), PASS on the gap side (bb_on_gap, 127 trades, holdout 22 trades t 0.4).

## Spec (research/ideas/onh_retest.json)
NQ (ES as the second market), 5-minute decisions 09:40 → 10:30 ET, one trade a day, flat 15:55.
- Long: the session high made before the last 5-minute bar is above the overnight high (18:00–09:29) AND the last bar's low touched the
  overnight high AND it closed above it AND above the session VWAP. Short: the mirror at the overnight low.
- Entry at the next bar's open. Stop 1 tick beyond the retest bar's extreme (at least 0.05 ATR). Target rr × the stop.
- Grid, 8 variants: g ∈ {0 both sides, 1 only on the gap's side with |gap| ≥ 0.1 ATR, not in a roll window} × rv ∈ {0, 1.2} (session
  volume so far ÷ its 20-day average at that minute — "strong volume") × rr ∈ {2, 3}.
- Not in the test: his partial exit at "the next resistance" and the trailed rest (not a mechanical rule in the book), MACD (he uses it
  as a read, not a trigger).
Data 2010-07 → **2024-12-31**; cost 0.25 pt NQ / 0.10 pt ES. Data: the hole-filled `databento_20261110/edge_lab_live/cache`.

## Verdict
edge_lab's own verdict on 2010-2024 (screen with the 8-variant luck bar, walk-forward, controls, robustness, prop fit), printed as is:
VERDICT: PASS / FAIL. A PASS earns ONE look at 2025-01 → today under a new pre-registration and, after that, the question that matters
here — whether it raises the evaluation pass rate next to the flags. A FAIL closes it. Nothing here changes the live bot.

Program research/programs/onh_retest.py (runs build-exp/edge_lab once) → out/onh_retest.txt + out/onh_retest/ (edge_lab report).
