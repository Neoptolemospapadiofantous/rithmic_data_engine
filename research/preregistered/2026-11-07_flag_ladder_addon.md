# 2026-11-07 — Grids where they fit: a ladder of targets, and an add-on after the flag proves itself (written before the run)

Founder: "build and test all" (the expansion map of 2026-11-06: today's failed grids added size while the trade was going against us;
these put the grid where the market has already confirmed). Base = arm D (gap-side wick flags, NQ 2010-07 → 2026-11-05), replayed by
wick_flag_replay.cpp with the new options LADDER and ADD (verified: default and split outputs byte-identical; LADDER=1,1.5 reproduces
EXIT_TGT=split trade for trade). Net R at today's cost (1.36 pts + 0.5 on stops, per unit). Read-only; research/programs/flag_ladder_addon.py.
A — LADDER (equal parts off at k × the pole; the rest keeps the wick stop). Reference = the split (½ at 1 ×, ½ at 1.5 ×), the one exit
    that passed. L1 quarters 1 / 1.25 / 1.5 / 2 · L2 thirds 1 / 1.5 / 2 · L3 halves 1 / 2.
    PASS (each; 3 tests → p ≤ 0.0167): paired per trade vs the split ≥ +0.03 R in BOTH 2019-22 and 2023-26, bootstrap p ≤ 0.0167.
B — ADD-ON, once per trade, same stop and target (measured move): B1 STRENGTH = a stop order at entry + 0.5 R; B2 RETEST = after price
    has been at +0.5 R, a limit back at the entry.
    PASS (each; 2 tests → p ≤ 0.025): R per session (units of one base unit; the add counts as a second unit) vs base > 0 in BOTH eras,
    paired session bootstrap p ≤ 0.025, AND on the Lucid Flex lineup (M · M · C · F, $130 per unit) at 50 % edge P(never paid) not
    higher than base in either period, and the zero-edge rows not showing the same gain.
A pass → a paper / dry variant, forward-tested; nothing live changes from this.

## Amendment (written after A/B's first run, BEFORE B3 is run)
B passed at trade level but failed the account clause at $130 per unit (the add doubles risk). B3 = the same add-on rules at the SAME
starting risk budget: $65 per unit (half size at the break, the second half only after +0.5 R / on the retest) — B3a strength, B3b
retest — vs base $130 (one unit). Account rule as above (P(never paid) ≥ 3 points lower in BOTH periods at 50 % edge, paid ≤ 6 months
not lower, zero-edge rows not showing the same gain) + Lucid Pro funded past the buffer (funded_after_buffer.py rules) as the cascade
replacement check: P(blown) not higher. No new replay — same B1 / B2 trades, sized $65.

## Results
(appended after the run)
Run 2026-11-07 (research/programs/flag_ladder_addon.py → out/flag_ladder_addon.txt; flag_addon_halfsize.py → out/flag_addon_halfsize.txt).
A **FAIL — closest yet on the exit side.** Per trade vs the split, 2010-18 / 2019-22 / 2023-26: L1 quarters 1/1.25/1.5/2 +0.001 / +0.044 /
+0.032, p 0.0196 (bar 0.0167); L2 thirds 1/1.5/2 +0.022 / +0.050 / +0.023 (2023-26 under 0.03), p 0.045; L3 halves 1/2 +0.036 / +0.014 /
−0.014, p 0.47. Split reference +0.255 / +0.565 / +0.437 R per trade.
B **trade level PASS, account FAIL.** R per session vs base: B1 add on strength (+0.5 R, 66 % of trades get the add) +0.107 / +0.187 /
+0.153, p < 0.0001; B2 add on the retest (51 %) +0.092 / +0.038 / +0.126, p 0.009. Lucid lineup at 50 % edge, never paid 2019-24 /
2025-26: base 6 / 27 %, B1 8 / 27 %, B2 8 / 27 % (at $130 per unit the add doubles risk).
B3 (equal starting risk, $65 + $65) **FAIL**: lineup never paid 5 / 27 % (strength) and 14 / 27 % (retest) vs 6 / 27 %; funded Lucid Pro
blown 20 / 20 % (strength), 15 / 16 % (retest) vs 31 / 16 % — not lower in both periods.
Reading: once a gap-side flag is +0.5 R the continuation is strong enough that a second unit earns (trade level, both eras), but on the
accounts the extra exposure on the trades that then fail costs about what it earns. Nothing changes; the ladder (L1) is the one to watch
forward next to the split.
