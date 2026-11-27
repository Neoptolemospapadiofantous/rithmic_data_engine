# 2026-11-06 — What does an 80 % win rate cost? Small targets on the flags (written before the run; descriptive)

Founder: "I want to be getting at least 1-2 trades a day at least 100 usd 80%". Measure, not adopt: the same flags with the target at a
small multiple of the risk. Pool = every chart its own instance, both sides, 09:45-15:00 (flag_daily2's configs) replayed with
EXIT_TGT = r0.25 / r0.5 (target 0.25 / 0.5 × R from the entry, stop unchanged) → out/flag_highwr/tgt{25,50}_tf{1..5}.csv; the measured
move (out/flag_daily2/) for reference. Per target, 2019-22 / 2023-26: win rate (target hit), R per trade net of cost, trades a day,
first two a day, gap side only and both sides, and the $ per winning trade at $130 / $400 risk. Read-only; research/programs/flag_highwr.py.
No decision rule: this states what the 80 % ask costs in edge.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_highwr.py → out/flag_highwr.txt), first two flags a day, 2019-22 / 2023-26:
| target | side | a day | win rate | R per trade | avg win |
|---|---|---|---|---|---|
| 0.25 R | both | 1.28 / 1.36 | 70.5 / 72.1 % | −0.18 / −0.16 | +0.20 R |
| 0.25 R | gap | 0.66 / 0.67 | 71.2 / 73.0 % | −0.17 / −0.15 | +0.20 R |
| 0.5 R | both | 1.28 / 1.37 | 62.2 / 64.5 % | −0.13 / −0.10 | +0.45 R |
| 0.5 R | gap | 0.66 / 0.68 | 64.3 / 65.7 % | −0.10 / −0.08 | +0.45 R |
| measured move (bot) | both | 1.30 / 1.38 | 13.1 / 11.3 % | +0.19 / +0.01 | +7.1 R |
| measured move (bot) | gap | 0.66 / 0.69 | 15.0 / 14.4 % | +0.40 / +0.31 | +7.3 R |
Even a 0.25 R target reaches only ~71-73 %, not 80 %, and every small target LOSES after cost. The flags' edge is the rare big winner
(≈ 15 % of trades, +7 R each); a small target cuts it off and keeps the full losers.
