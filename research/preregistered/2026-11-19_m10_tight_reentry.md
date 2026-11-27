# The 10:00 trade with a tight stop and re-entries (pre-registered 2026-11-19, before the run)
Founder: "instead of doing it like this can we have lets say 20 points stop and with the possibility of re entry".
Program research/programs/m10_tight_reentry.py → out/m10_tight_reentry.txt.

FLAGS — not re-run: the flag rule already IS a tight stop with a re-entry. Its stop is the wick (median 11 pts 2020-24, 20 pts 2025-26)
and the second flag of the day is the re-entry; "up to 2 a day" was the best of 2 / 3 / 5 in the 2026-11-08 management grid.

10:00 TRADE — new. Today its stop is 0.15 × ATR(14) (92 pts on 2026-11-19). Tested here:
- stop S = 20 / 30 / 40 points at today's ATR (614), i.e. 0.033 / 0.049 / 0.065 × ATR, so the same stop in proportion in every year
  (a fixed 20 points is 1 % of price in 2010 and 0.07 % today); the fixed-point version is also printed for 2025-26 only;
- entries: 1 (no re-entry), up to 2, up to 3. After a stop-out, a re-entry is a stop order at the ORIGINAL 10:00 entry price in the
  signal's direction (price has to come back through it), allowed until 10:30 or until 11:30;
- every entry: its own stop S from its fill; the profit side is unchanged — part off at +0.15 ATR, the rest stop to its entry, 15:54;
- conservative fills: stop first in a shared minute; a re-entry can be stopped in the minute it fills.
Sizing: every ENTRY risks the same dollars as today's single entry (so contracts = 0.15 ATR ÷ S of today's, and the cost of 0.25 pt a
contract is charged on that larger count). Result in units of today's risk (U) per signal day, summed over the day's entries; the worst
day is −(number of entries) U.
15 looks (3 stops × no re-entry, + 3 stops × 2 / 3 entries × 2 cut-offs). PASS = net U per signal day above the base in 2010-19, 2020-24
AND 2025-26, paired t ≥ 2 over 2010-26. Printed: green days, average entries a day, worst day, share of days the first entry is stopped.
