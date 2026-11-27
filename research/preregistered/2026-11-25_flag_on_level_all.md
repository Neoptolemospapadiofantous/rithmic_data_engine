# Flags on a level — every other flag list (pre-registered 2026-11-25, before any run)

Founder, after flag_on_level (arm F NQ list: FAIL, 0 of 11): "test all". The same test, unchanged, on the flag lists it did not cover.

## Lists (entry, stop and result taken from each list unchanged; nothing re-simulated)
- ES-F — research/programs/out/flags_abkcfg_trades_ES.csv: the deployed arm F rule on ES (1m, gap side), 2,647 trades.
- NQ-W / ES-W — out/wick_flag_engine_trades.csv / _ES.csv (wick_flag_parity.cpp): the wick-flag engine on its charts, BOTH sides, no
  gap rule; 4,221 / 4,541 trades. Entry bar = entry_bar_ep, stop = entry_px − dir × risk.
- NQ-P — research/programs/inputs_20261022/flagx_nq.csv: the /flags page's 3 / 4 / 5-minute flags, both sides, rows with a fill
  (entry_min > 0), 6,029 trades 2010-07 → 2026-10; entry minute = entry_min − 360 (the file counts from 18:00).

## Method — identical to preregistered/2026-11-25_flag_on_level.md with amendment 1
Levels from the hole-filled 1-minute cache of the list's own market; the 7 families (PD, PV, ON, PW, OR, VW, RN); classes ON-LEVEL
(level 0 – 1.25 R behind the entry), FIRST BREAK, RE-CROSSED; the 11 reads; periods P1 2010-19, P2 2020-26, L2 2024-11-06 →; the five
checks (≥ 80 kept in P1 and P2; P1 kept > rest with random-drop p ≤ 0.05 after Holm over the list's 11 reads; P2 kept > rest with
p ≤ 0.05; L2 kept ≥ all; real levels above ≥ 7 of 8 shifted sets), 5,000 draws, seed 20261125.
Only differences: cost = $5 a contract → NQ 0.25 pt, ES 0.10 pt; round numbers = 100 on NQ, 25 on ES.

## Verdict
Per list: PASS if at least one read passes all five checks. Overall: 44 reads; a read that passes in one list only is a lead to
confirm on the other market, not a filter. A filter candidate = the SAME read passing on NQ and on ES.

## Printed without a verdict
Per list: the result table, the nearest-structural-level distance buckets, and the trades without a usable bar / prior day.

Program research/programs/flag_on_level_all.py → out/flag_on_level_all.txt. One run (SMOKE=1: counts only). No rule changes after.
