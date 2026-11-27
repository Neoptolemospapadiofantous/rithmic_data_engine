# All 1m flags × the order book at the break (pre-registered 2026-11-10)

Founder (screenshot of /flags/research, 1m + "all flags" ticked): "check all flags on the 1m with the book".
Program: research/programs/allflags_1m_book.py → out/allflags_1m_book.txt. Written BEFORE the run; never edited after
(dated addenda only).

## Why
On arm F's 616 flags (book_lead.py / book_flag_visual.py, 2026-11-10) the pre-registered "fade the stack" FAILED and the reverse
("book with the flag") looked better — but post-hoc and non-monotonic by quintile. This is an out-of-sample check of that reading
on a different, larger flag set: every "all flags" 1m flag, both sides, every RTH session in the MBO era.

## Data
- NQ 1m bars data/edge_lab/cache/NQ.csv (NY wall-clock epochs). Sessions with a 09:30 first bar and ≥ 200 RTH bars.
- Book: Postgres book_1m (symbol NQ) avg_imbalance, 2023-03-01 → 2026-03-18 (296,302 RTH minutes, 100 % filled).
- Periods: P1 2023-03-01 → 2024-12-31, P2 2025-01-01 → 2026-03-19.

## Flags
- The /flags "all flags" detector, ported line by line in research/programs/allflags_after10.py `detect_all` (reused unchanged),
  1m chart, both sides every day (short side = mirrored bars), pole ≥ 0.05 ATR14 (prior 14 RTH ranges).
- Universe: triggered flags whose break bar is 09:35-15:30 ET (detectAll registers a flag only once a chart bar has closed at
  ≥ 09:40, so the earliest break is 09:40).
- Entry = 1 tick past the pause extreme (or the break bar's open if it gapped past), stop = 1 tick past the opposite pause
  extreme, target 2 × pole, flat at the 15:54 bar close. $5 / contract (0.25 pt), R = net pts / initial risk, $ per 1 NQ.
- **Break-bar fix (audit 2026-11-10 issue 2):** on the break bar the stop/target are judged on the bar path open → low → high →
  close (up bar, c ≥ o) or open → high → low → close (down bar), as wick_flag_replay.cpp does. Long side (mirrored): the entry is
  touched on the way to the high; target counts if high ≥ target; the stop counts only if it is reached AFTER the entry on the path
  (up bar: close ≤ stop; down bar: low ≤ stop). Later bars: stop first (worse of stop / open), then target.
- Primary = every flag independently (the book reading is per flag). Secondary = one position at a time across both sides
  (chronological, the next flag only after the open one exits).

## Book reading
book_1m avg_imbalance − 0.5 in the minute BEFORE the break bar, signed to the flag's side (+ = stacked WITH the flag).
Buckets = the arm F quintile edges, fixed: [−0.0127, −0.0041, 0.0019, 0.0091] → strongly against / against / neutral / with /
strongly with. Plus a simple split: with (> 0) vs against (< 0).

## Questions
1. R / trade by bucket, P1 and P2.
2. Does 'with' (bucket) and the > 0 split beat 'against' (bucket; < 0 split) in both periods?
3. Is the 'with' subset net > 0 in both periods, and better than random same-side entries (200 runs: each 'with' flag replaced by
   a random 1m close on the same day and side between 09:35 and 15:30, same stop distance and target distance, same exit rules)?
4. The same restricted to gap-side flags (gap = RTH open − prior RTH close, |gap| ≥ 0.1 ATR14, flag on the gap's side).

## PASS (all, for the primary universe)
- 'with' bucket OR the > 0 split beats 'against' by ≥ +0.10 R in BOTH periods, with pooled one-sided p < 0.05 (Welch t);
- the 'with' subset net > 0 in both periods;
- it beats the random same-side control in ≥ 90 % of the 200 runs (both periods);
- the 5 buckets are roughly monotonic: Spearman (bucket rank vs mean R) ≥ 0.6 in both periods.
A pass is a candidate for a forward test, not a rule.

## ADDENDUM 2026-11-10 (founder: "first 1h as well") — written before any outcome was computed (no numbers seen)
Add a FIRST-HOUR window: the same flags restricted to break bars 09:40-10:30 ET (detectAll cannot register a flag before a chart
bar closes at ≥ 09:40, so 09:31-09:39 is impossible by construction). Every question (buckets, with vs against, profitability,
random control — random minutes drawn from 09:40-10:30 —, gap-side subset) is reported for it next to the full-day universe, and the
same PASS rules are applied to it separately. Two universes are judged → note that one pass out of two is weaker evidence.
