# Evaluation: stopped out before the move — stop distance, size, re-entry, second break (2026-11-30)

Founder 2026-11-30, after the first live flag (10:52 ET, long 27,050.90, stopped 27,033.72 eight seconds later, price then went up):
"it went our way but got stopped out" → "is there a way to find the best way to enter or better way to trade this?" → "add these to the tests".

Program research/programs/eval_entry.py → out/eval_entry.txt. Same account, costs, starts and method as 2026-11-30_eval_abc.md (live
list, each flag followed on 1-minute bars to 15:55; LIVE must reproduce 52 % / 48 % within 1 point or nothing is judged). A flag that
appears while an earlier one is still open (possible here because trades last longer than in the list) is not seen: no trade, no slot.

Limit of the method, known before the run: inside one minute the order of the high and the low is assumed (up bar: open, low, high,
close; down bar: open, high, low, close). T3 and T4 depend on that order more than the other tests (today's entry, stop and
recovery happened within three minutes). A pass here needs a tick-level check before any engine work.

## T1 — how far do winners dip first (measurement, not judged)
Every taken flag (stop ≤ 30 pts) followed with NO stop: does it reach its own target before 15:55, and what was the worst point
against the trade before that. Reported by period: share reaching the target with the live stop / with no stop; share of the
no-stop winners that the live stop removed; the dip of the no-stop winners (median, 75th, 90th percentile, in points and in × the
live stop); for a stop at 1 / 1.25 / 1.5 / 2 / 3 × the live distance: share reaching the target, net points and net R per flag.

## T2 — wider stop (account run)
- W1.5×20: stop 1.5 × the live distance, 20 MNQ, skip over 30 pts.
- W1.5×13: stop 1.5 ×, 13 MNQ (same $ at risk), skip over 45 pts.
- W2×10: stop 2 ×, 10 MNQ (same $ at risk), skip over 60 pts.
- FLAG×10: stop past the flag's extreme (replay `EXIT_STOP=flag`), 10 MNQ, skip over 60 pts.
Target unchanged (the flag's own, or the pass price).

## T3 — re-entry after a stop (account run)
After a flag is stopped (not by the day limit), if price trades back through the entry price within 10 minutes: enter again at
that price with the same stop and target. It uses the day's second slot (no re-entry after the second flag).

## T4 — second break only (account run)
The first break is not traded. If price then trades down to the live stop within 10 minutes and back through the entry price
within 10 more: enter there, stop 1 tick past the low of that dip, same target, skip over 30 pts. No dip-and-return → no trade, no slot.

## Decision rule, fixed before the run
RECOMMENDED only if: pass rate ≥ LIVE + 5 points on MAIN and on RECENT; median sessions to pass ≤ LIVE + 5; pass rate ≥ LIVE in at
least 4 of the 5 start years 2022–2026. A recommendation is a candidate for a tick-level check and a forward test; nothing here
changes the live bot.
