# The 45-minute path into the entry — ES confirmation for gap retest and cascade (pre-registered 2026-11-27, before any run)

Founder: "how can we improve our WR for all of the set ups with path direction or levels" → "test".
Seen on NQ (2026-11-24_path_winrate): gap retest × path of the last 45 minutes PASS (straight third 47 / 60 / 48 % wins vs 41 / 42 / 37 %);
cascade same direction, z 1.97 (FAIL). ES lists were not in that test. Expected: gap retest confirms, cascade does not.

## Data
ES walk-forward lists es_gap_or_retest__full and es_cascade__full (frozen, edge_lab_filled), ES hole-filled 1-minute cache, R = net points ÷ stop points.
Path = signed efficiency of the ES 1-minute closes over the 45 minutes before the entry, with the trade (path_winrate.py's `eff`).
Cuts are the NQ ones, unchanged: gap retest choppy ≤ +0.14, straight ≥ +0.26; cascade choppy ≤ +0.20, straight ≥ +0.32.
Periods 2010-19 and 2020-26. ES trades fall on many of the same days as the NQ ones: this is a second market, not independent days.

## CONFIRMED for a leg needs all
1. Straight vs choppy: win rate ≥ +5 points and mean R not lower, in both periods; z of the win-rate difference over all years ≥ 2.
2. The skip rule (drop the choppy group): the skipped trades' mean R ≤ 0 in both periods and the kept trades' mean R above the all-trades mean in both.
≥ 100 trades a group over all years, else NOT ENOUGH DATA.
Printed: the same table for the NQ lists (seen), NQ trades after 2026-11-05 from the live lists, trades and total R kept / skipped.

Program research/programs/path45_es_confirm.py → out/path45_es_confirm.txt. One run. No rule changes after.
