# After both gap-side flags fail, take the first flag on the other side (pre-registered 2026-11-25, before any run)

Founder, on 2026-11-25 (gap down, two gap-side shorts stopped at 09:49 and 10:32, then a long flag at 12:02 "flew"): "test that" —
after both gap-side flags fail, treat the day as turned and take the first flag AGAINST the gap.

Known before the run (ledger): flags against the gap −0.26 R in 2023-26 and ≈ 0 before (flag_confluence_context); the deployed rule
after 11:30 ≈ 0 (2026-11-25 window replay); flags after the turn measured from the day's high / low (flag_turn.cpp) did not hold.
Expected result: FAIL.

## Data and engine
Hole-filled NQ 1-minute cache (second drive, edge_lab_filled/cache). The deployed rule = config/abk_flags_config.json replayed by
research/programs/wick_flag_replay.cpp (the bot's own TrendStrategy; the ungated output equals out/flags_abkcfg_trades_filled.csv).
Net R = (points − 0.25) / R ($5 a contract). Periods P1 2010-19, P2 2020-26, L2 2024-11-06 →.

## Trigger
A day on which the deployed rule took its 2 trades and BOTH ended at the stop. Trigger minute = the 1-minute bar in which the
second trade's stop price traded (from the entry bar on). Everything after is decided from bars later than that minute.

## The trade
The same flag rule with the gap rule off (both sides can form), same entry, stop, 2 × pole target, flat 15:55, earnings / CPI skip.
Taken: the FIRST flag against the gap after the trigger minute, one a day. Three windows for that entry:
- T1 until 11:30 (the rule's own window) · T2 until 13:30 (PRIMARY) · T3 until 15:00.

## Controls (same engine, same exits)
- C1 other days: on every day WITHOUT the trigger, the first against-gap flag after a minute drawn at random from the trigger
  days' own trigger minutes (seed 20261125), same window as T2. Is "after two failures" better than against-gap flags in general?
- C2 third try: on the trigger days, the first GAP-side flag after the trigger minute, same window as T2. Did the day turn, or is
  any later flag as good?

## Verdict — PASS needs all, else FAIL
1. T2: ≥ 100 trades in P1 and ≥ 80 in P2.
2. T2 mean net R > 0 with t ≥ 2 in P1 (Holm over T1-T3 on the P1 one-sided p) and > 0 with t ≥ 1 in P2; L2 mean ≥ 0.
3. T2 mean R above C1's mean R (2010-26), Welch one-sided p ≤ 0.05.
4. T2 mean R above C2's mean R (2010-26).
A PASS is a candidate for a dry arm (forward only), not a rule change.

## Printed without a verdict
Trigger days a year and the trigger-minute distribution; T1 / T3 / C1 / C2 tables; win rate and total R; the day's result with and
without the extra trade (deployed rule's 2 losses + T2).

Program research/programs/flag_turn_after_fail.py (drives build-exp/wick_flag_replay_gate, GATE_FILE option added to
wick_flag_replay.cpp for this test) → out/flag_turn_after_fail.txt. One run (SMOKE=1: trigger counts only). No rule changes after.
