# Flags and pullbacks ON a level — the level under the flag (pre-registered 2026-11-25, before any run)

Founder: "I wanna test flags or pullbacks on levels".

Already closed (ledger, not re-run here): a level AHEAD of a flag as a skip rule or target (flag_room_zones, flag_level_target,
level_skip_trail, level_front_run); bounces at levels without a flag in six forms (level probability map 50.0 % on 99,838 touches,
higher-timeframe bounce 0/16, resting entries 0/48, level to level, next candle 0/108, first signal + order flow FAIL); "pole broke a
level" on the older 3-5m flags (helped bulls 2010-24, −0.09 R in 2025-26); flags "at a level" in vwap_flags_sd (−1.5 pts, older method).

Not tested: the level BEHIND the entry on the flags we run — the flag's pullback rests on a level, or the pole broke a level and the
flag is the retest of it. That is this test. Expected result from the ledger: FAIL.

## Data
- Trades: research/programs/out/flags_abkcfg_trades.csv — the deployed arm F rule (1m gap-side wick flags, ≤ 2 a day), 3,068 trades
  2010-07 → 2026-11-05. Entry, stop and result are taken from the list unchanged; nothing is re-simulated.
- Bars for the levels: hole-filled NQ 1-minute cache (second drive, edge_lab_filled/cache/NQ.csv; ET wall-clock epochs).
- Net R per trade = (points − 0.25) / R, R = |entry − stop| ($5 a contract, charged once).
- Periods: P1 2010-19 (discovery), P2 2020-26 (confirmation), L2 = 2024-11-06 → end.

## Levels (all fixed before the entry minute), in 7 families
PD prior-day RTH high / low / close · PV prior-day POC / value-area high / low (70 %, level_skip_trail.py profile) · ON overnight
high / low (18:00 → 09:29) · PW prior-week RTH high / low · OR the 09:30 open and, from 09:45, the 09:30-09:44 high / low ·
VW RTH VWAP through the previous minute · RN round 100s.
STRUCT = PD ∪ PV ∪ ON ∪ PW.

## Classes (x = distance of the level BEHIND the entry, in the trade's direction)
- ON-LEVEL: 0 ≤ x ≤ 1.25 R — the level lies between the entry and 0.25 R beyond the stop (the flag sits on it).
- FIRST BREAK: ON-LEVEL and no RTH bar from 09:30 up to 30 minutes before the entry traded beyond that level in the trade's
  direction (the pole is the session's first break of it; the flag is the first retest).
- RE-CROSSED: ON-LEVEL and not FIRST BREAK (the level had already been traded through earlier in the session).

## The 11 reads
ON-LEVEL for each of the 7 families (7) · STRUCT ON-LEVEL, STRUCT FIRST BREAK, STRUCT RE-CROSSED (3) · any family ON-LEVEL (1).

## Verdict per read — PASS needs all five, else FAIL
1. ≥ 80 kept trades in P1 and in P2.
2. P1: kept mean R > rest mean R, random-drop p ≤ 0.05 after Holm over the 11 reads (p = share of 5,000 random subsets of the same
   size from P1 with a mean ≥ the kept mean; seed 20261125).
3. P2: kept > rest and random-drop p ≤ 0.05 (unadjusted).
4. L2: kept mean R ≥ the mean of all L2 trades.
5. Shifted-level control: the same class with every level moved by ±0.25 / 0.5 / 0.75 / 1.0 × ATR14 (8 shifted sets, 2010-26
   pooled) — the real kept mean is above at least 7 of the 8.
A PASS is a filter candidate for the dry arm (forward only), not a trade change.

## Printed without a verdict
- The mirror class (level 0 – 1.25 R AHEAD of the entry) per family, for comparison.
- Net R by distance of the nearest STRUCT level behind the entry (0-0.5, 0.5-1.25, 1.25-3, 3-6, > 6 R, none).
- Win rate, trades a year and total R of the kept set per read.
- Sanity: share of list entries inside the cache's entry bar.

Program research/programs/flag_on_level.py → out/flag_on_level.txt. One run (SMOKE=1 prints trade and class counts only, no
results). No rule changes after the run.

## Amendment 1 (2026-11-25, after the SMOKE counts, before any result was computed)
The first draft split ON-LEVEL into RETEST (the 30 bars before the entry traded ≥ 1 R beyond the level) and STANDING. The counts showed
the split is empty by construction: 571 of 572 P1 trades were RETEST, because a 1-minute pole always starts more than 1 R (a few
points) beyond a level that lies inside the flag. Replaced by FIRST BREAK / RE-CROSSED above. Number of reads (11), checks and
everything else unchanged. No R, win rate or p-value had been printed.
