# Funded stage: calmer exits for the 40 % consistency rule (pre-registered 2026-11-27, before any run)

Founder: "we wanna get the home run to pass eval and then go for static" → "for the consistency rule".
Known before the run: funded book on static 0.10 ATR / 2 R exits 10 % paid ≤ 6 months vs 61 % (2026-11-27_static_exits_our_setups);
a static stop with no target was about equal on flags and cascade (a lead). Expected: FAIL (the rule rarely binds at 1 MNQ).

## Setup (as pass_big_fund_small / static_exits_our_setups)
Lucid Pro 50K via prop_pipeline.run_pipeline; evaluation = flags with their own exits at 2 NQ (unchanged in every row); starts every session
2021-11-26 → 2025-11-05; $300 budget; fee $50 (verdict) and $103.20 (printed); 1 tick slippage; frozen lists. Funded book = flags, 10:00 hold,
cascade, weak day at 1 MNQ each. Two runs a row: stop at the first payout (speed) and the full 12 months (payout count, net).

## Rows
- A baseline: own exits.
- A0 ceiling, not tradable: baseline with the consistency rule switched off — the most any cap could gain.
- B day profit cap: the day's closed $ of the book capped at $200 / $300 / $400 / $600 / $1,000 (day-level min(day, cap): an approximation
  of the executor's daily_profit_cap that understates it on days that touched the cap and fell back).
- C static stop, no target: flags 0.10 ATR, cascade 0.20 ATR, held to 15:55; hold and weak day own exits.
- D wide targets: flags 0.10 ATR stop and cascade 0.20 ATR stop with a 4 R or a 6 R target; the others own exits.
- E = C with the $600 day cap.
PRIMARY: B at $600.

## Verdict
PASS needs the primary to be paid within 6 months ≥ baseline + 5 points (first-payout run, $50 fee) AND a higher mean net in the full
12-month run. Another row doing so is a lead. If A0 itself is within 5 points of A, the rule does not bind and nothing can pass.
Printed: how many payout-eligible days the consistency rule blocked in the baseline.

Program research/programs/funded_consistency_caps.py → out/funded_consistency_caps.txt. One run. No rule changes after.
