# Weak-day long × the path before the open (pre-registered 2026-11-27, before any run)

Founder: "how can we improve our WR for all of the set ups with path direction or levels" → "test" (the last untested leg for path).
Known: path reads raise the win rate 5-16 points on gap retest / cascade since 2020 but only NQ gap retest keeps more R; the weak-day long
(buy 09:30, sell 15:55, no stop) was never read by path. Ledger: a gap-down weak-day long was picked once in a greedy book. Expected: FAIL.

## Data
weak_day_long__full walk-forward list (frozen, NQ), hole-filled NQ 1-minute cache. Result unit = net points ÷ ATR (the list's atr); win = net > 0.
Periods 2010-19, 2020-24, 2025-26. ES twin es_weak_day__full on ES bars as confirmation.

## Reads (all known at 09:29; signed for a long)
- O1 overnight path: signed efficiency of the 1-minute closes 18:00 → 09:29.
- O2 pre-open path: the same over 08:45 → 09:29.
- O3 gap: 09:30 open above vs below the prior RTH close.
O1 / O2: top third vs bottom third, cuts fixed on 2010-19. O3: gap up vs gap down. Both directions are read (a long after weakness may
work better AGAINST the overnight path).

## PASS for a read needs all
1. ≥ 20 trades a group in 2010-19 and 2020-24, ≥ 10 in 2025-26.
2. The same group ahead in all three periods by ≥ 5 win-rate points with a mean result not lower.
3. z of the win-rate difference 2020-26 ≥ 2 in absolute value, Holm-adjusted over the 3 reads p < 0.05.
4. ES twin: the same group ahead on win rate in 2010-19 and in 2020-26.
A pass is a candidate for the forward record, not a filter to build.

Program research/programs/weak_day_overnight_path.py → out/weak_day_overnight_path.txt. One run. No rule changes after.
