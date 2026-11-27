# How much human randomness does the 10:00 momentum $300 plan survive? (pre-registered 2026-11-11, before any run)

Founder: "when I do discretionary I take into account randomness … I can't be 100 % accurate. Still can make 300-400 usd a day. How
can we take into account some randomness and contain it". Plan = the validated $300 target / 30-pt stop, 1 NQ, 10:00 momentum side
(2026-11-11_m10_validate.md). The founder's one recorded day (2026-11-05): 1 NQ, ~20-pt scalps held 10-15 s, one trade off plan.

## Noise, one factor at a time (2020-26 signal days, 1m bars, hole-filled cache, $5)
N1 entry delay: uniform 0-1 / 0-2 / 0-3 / 0-5 minutes after 10:00 (enter at that minute's open).
N2 worse entry price: uniform 0-1 / 0-2 / 0-4 pts adverse.
N3 early exit: take profit at a random 50-100 % / 70-100 % of the $300 target (banks early, as on 11-05).
N4 stop by feel: stop × uniform 0.7-1.3 / 0.5-1.5.
N5 skipped days: 10 / 20 / 30 % of signal days not traded.
N6 off-plan trades: on 10 / 20 / 30 % of NON-signal days, one trade in a random direction with the same target / stop.
Each cell: 500 simulated "versions"; report median $/yr, 5th-95th percentile $/yr, % of versions with 2020-26 net > 0, winning-day %.

## Combined "realistic you"
N1 0-2 min + N2 0-2 pts + N3 70-100 % + N4 0.7-1.3 + N5 10 % + N6 10 % → same report. Then "contained": the same with N1 ≤ 1 min and
N6 = 0 (the two guardrails we expect to matter) → same report.

## Read-out (information, no PASS gate)
Which noise costs the most $/yr; the guardrails = the noises that take the median below half of the exact plan or put > 20 % of versions
below zero. Program research/programs/m10_human_noise.py → out/m10_human_noise.txt.

## Result 2026-11-11 (after the run; rules unchanged) — out/m10_human_noise.txt
Exact plan 2020-26: +$3,551/yr, 76 % winning days (272 signal days). One noise at a time (median $/yr, all versions > 0 unless noted):
late entry 0-1 / 0-2 / 0-3 / 0-5 min +3,413 / 2,627 / 2,362 / 2,004 · worse entry 0-1 / 0-2 / 0-4 pts +3,154 / 2,756 / 1,962 · take profit
at 70-100 % / 50-100 % of $300 +2,623 / 1,997 · stop by feel ×0.7-1.3 / ×0.5-1.5 +3,614 / 3,532 (harmless) · skip 10/20/30 % of days
+3,204 / 2,817 / 2,477 · off-plan trades on 10/20/30 % of other days +3,202 / 2,845 / 2,677 (5th pct down to +395).
COMBINED "realistic" (≤2 min late, ≤2 pts worse, profit at 70-100 %, stop ×0.7-1.3, skip 10 %, off-plan 10 %): **+$610/yr, 5th..95th
−1,066 .. +2,066, 74 % of versions > 0.** CONTAINED (≤1 min late, no off-plan trades, rest the same): **+$1,629/yr, +673 .. +2,478,
100 % > 0.** Costs add up because the edge is only ~5 pts a trade: each human habit takes 0.5-2 pts. Guardrails, by size of cost:
enter at 10:00 with a pre-set order (late / worse entry), let the $300 target fill (early exits), no trades outside the plan. Stop
placement by feel costs nothing.
