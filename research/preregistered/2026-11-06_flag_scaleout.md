# 2026-11-06 — Scale out: half off a few points in, the rest at break-even and trailed / the measured move; then size up (written before the run)

Founder: "the flags can be trail since its a few points for wr, size up". Not tested before: the split exits so far banked the first half
at 1 × the pole (2026-11-06_flag_battery2.md). Here the first half comes off at x × R from the entry (x = 0.25 / 0.5 — the high win
rate of 2026-11-06_flag_high_winrate.md), then the second half:
  "be"      stop to the entry, target = the measured move (the bot's own target);
  "betrail" stop to the entry, then trailed 1 tick past the previous completed chart bar, no target.
Replay: wick_flag_replay.cpp SPLIT_FIRST=x [SPLIT_REST=be|betrail] on arm D's config (gap side, $130 risk) → out/flag_scaleout/*.csv
(default and old split output verified byte-identical). Read-only; research/programs/flag_scaleout.py.
V1 x 0.25 + be · V2 x 0.25 + betrail · V3 x 0.5 + be · V4 x 0.5 + betrail.
Trade level vs arm D (measured move): win rate (a trade is a win if its net $ > 0), R per trade, R per session, 2019-22 / 2023-26.
PASS (each; 4 tests → p ≤ 0.0125): R per session vs arm D > 0 in BOTH eras, paired session bootstrap p ≤ 0.0125.
SIZE UP (each variant, reported for every variant, decided only for passers): Lucid Flex 50K at $130 / $195 / $260 risk, alone and
M · M · C · F; a passer is adopted as a paper candidate only if at 50 % edge some size gives P(never paid) ≥ 3 points lower than the
current best ($130 measured move) in BOTH periods, P(paid ≤ 6 months) not lower, and the zero-edge rows do not show the same gain.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_scaleout.py → out/flag_scaleout.txt). **All four FAIL; no size rescues them.**
| exit | win rate 2019-22 / 2023-26 | R per trade | R per session vs arm D | p |
|---|---|---|---|---|
| arm D measured move | 20 / 19 % | +0.44 / +0.34 | — | — |
| V1 half at 0.25 R + break-even | 50 / 69 % | +0.08 / −0.05 | −0.137 / −0.154 | 1.00 |
| V2 half at 0.25 R + BE trail | 56 / 69 % | −0.07 / −0.08 | −0.197 / −0.166 | 1.00 |
| V3 half at 0.5 R + break-even | 61 / 66 % | +0.17 / +0.01 | −0.107 / −0.135 | 1.00 |
| V4 half at 0.5 R + BE trail | 62 / 66 % | −0.05 / −0.02 | −0.185 / −0.144 | 1.00 |
The win rate triples, the edge goes to ~0: a stop at the entry after only 0.25-0.5 R is hit by normal noise before most measured moves
arrive, so the big winners that pay for the flags become scratches. Account (50 % edge, in M · M · C · F, never paid 2019-24 / 2025-26):
every variant at $130 / $195 / $260 is 8-14 / 27 % vs the current 6 / 27 %; alone 97-100 %.
