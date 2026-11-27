# "$100-500 and done" on every validated day setup, and the daily book of them (pre-registered 2026-11-11, before any run)

Founder: "so basically we have as many high win rate days as possible. treat each day for like a 100-500 usd days. for the gap as well."

## Setups (entries unchanged from their validated rules; NQ 1m bars, hole-filled cache, 2010-07 → 2026-11)
M10  10:00 momentum (m10_validate.side) — market at the 10:00 open.
ORB  ORB 15 on the gap side (|gap| ≥ 0.1 ATR): range 09:30-09:44; stop order 1 tick beyond the range on the gap side, first touch
     09:45-11:30; fill = max(trigger, bar open).
GR   gap retest (research/ideas/gap_or_retest.json): gap ≥ 0.1 ATR; first 5-minute bar 09:35-14:00 whose low (high) touches the 15-minute
     range high (low) and closes back above (below) it on the gap side → market at the next bar's open.
WV   weakness × VIX: prior session IBS ≤ 0.3 and the prior VIX close ≥ 20 → long at the 09:30 open.
## Exit grid (1 NQ, $5): target T = $100 / 200 / 300 / 500 (= 5.25 / 10.25 / 15.25 / 25.25 pts); stop S = 1× / 2× / 3× the target pts.
Same bar = stop first; flat at the 15:54 close. One trade per setup per day.
## Book
The four on ONE account: the first setup to trigger owns the day (one trade a day). Same grid.
## Read-outs (2011-19 / 2020-26 / 2025-26): days traded, green %, $/day, t, worst day, max DD; per setup and for the book.
Controls: each setup with a coin side on its own entry minutes (200 seeds).
## Verdict (fixed now)
A setup cell is GOOD if 2020-26 green ≥ 65 %, $/day > 0 with t ≥ 2 and above its coin p95, and 2011-19 $/day > 0. The book cell is
GOOD on the same terms plus ≥ 50 % of sessions traded. 4 × 12 + 12 = 60 cells → a lone pass with t < 3.0 is a candidate only.
Program research/programs/daily_target_book.py → out/daily_target_book.txt.

## Result 2026-11-11 (after the run; rules unchanged) — out/daily_target_book.txt
Method issue found while reading (t −45 on ORB, > |10|): ORB enters with a STOP order inside a minute, and the stop-first rule counted the
whole entry minute's adverse range against 5-25 pt stops — including prices traded BEFORE the fill. A second run with the entry minute
excluded (optimistic bound; not pre-registered, stated) brackets the truth for ORB. M10 / WV / GR enter at a bar's OPEN, so the first run
is the correct one for them. Results (2020-26 unless noted, 1 NQ, $5):
- **M10** GOOD in 5 cells ($200/3×, $300/2×, $300/3×, $500/2×, $500/3×): green 70-84 %, +$47-144/day, t 2.5-4.3 (the validated plan).
- **WV** (weak close + VIX ≥ 20, long the open) GOOD in 4 cells ($300 and $500 targets, 2-3× stops): green 74-84 %, +$59-115/day,
  t 2.3-3.8 — but 2011-19 ≈ 0 (+$1 to +$87, t ≤ 1.6) and 2025-26 −$96 to +$118: candidate only (t < 3 in 3 of 4; weak early era).
- **ORB** (gap side) no GOOD cell under either bound; with $ targets 2025-26 is negative in every cell. **GR** (gap retest) no GOOD cell,
  every 2025-26 cell ≤ +$15. The gap side's edge lives in its validated LONG exits (ORB midpoint stop to 15:55; GR 2:1), not in a
  small $ target.
- **BOOK** (first trigger owns the day, ~69 % of sessions): GOOD only at $500 / 3× (green 77-78 %, +$64-68/day, t 2.7-2.9, worst
  −$1,520, DD $17-19k; 2011-19 +$19-20, 2025-26 +$12) under BOTH bounds — t < 3.0 → candidate only; the gap legs fill most of its days
  at ≈ 0, the money comes from M10 and WV days.
