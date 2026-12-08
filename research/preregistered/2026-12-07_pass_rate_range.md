# How sure is the evaluation's pass rate, and when is the live record "broken" — pre-registered 2026-12-07, before any run

Founder 2026-12-07: "what are some other tests" → "test all now" (items 4, 5, 6 and 7 of the list given; item 8 is
`2026-12-07_first_session_month.md`; item 9, Nasdaq-100 reconstitution days, is about one event a year and is not tested).
Run in market hours on the founder's word: the live bot is flat and its day filter has stood it aside for today; the program
reads files on the second drive only, at the lowest CPU and disk priority.

Why: every evaluation test so far quotes ONE pass rate per rule and judges filters on gaps of 5 points. The starts overlap
(a start on Monday and one on Tuesday share almost all their days), so nobody knows how wide the real range is, or how many
failed evaluations in a row would be ordinary bad luck.

Program `research/programs/pass_rate_range.py` → `out/pass_rate_range.txt`. Shared code of `eval_from_962.py` unchanged.
List: the live rule's list as `step_ablation.py` builds it (`config/abk_flags_config.json`, `wf_to` 90, the four skip files),
made again here. Sessions 2021-11-26 → 2026-09-30 for starts, later sessions only as a tail.

Rules: LIVE = that list on small-gap days, at most 2 flags a day, stop limit 40 points; EVERY DAY = the same without the
gap-size filter. States: FRESH (a new evaluation: balance 0, level −$2,000) and NOW (the live account: −$220.00 / −$1,182.20).

## 1. The range (measurement)
Circular block bootstrap of the calendar: a synthetic run of sessions is made of random blocks of 20 consecutive real sessions
(each session keeps its own flags and minute paths), as long as the real one; an evaluation starts on every session of it; the
pass rate is the share that pass within 40 sessions. 200 synthetic calendars (fewer if the run would exceed ~20 minutes, never
under 100; the number is printed), seed 20261207, the SAME calendars for every rule and state. Printed: the real pass rate,
the bootstrap's 5th, 50th and 95th percentile.

## 2. Judged (2): is the day filter's gain larger than the noise?
For FRESH and for NOW: the difference LIVE − EVERY DAY on each synthetic calendar (paired). The gain is REAL only if the 5th
percentile of the paired difference is above 0. (2026-12-06 measured +10 / +5 points from NOW on the real calendar.)

## 3. The stop rule for the live record (measurement, no judgment)
Chains on the real calendar: from every start, evaluations of the LIVE rule one after another, each FRESH, the next starting on
the session after the last one ended, until the first pass (or the data ends). Printed: the share of chains with 0, 1, 2, …
failed evaluations before the first pass, and K = the smallest number such that fewer than 5 % of chains had K or more failures
first. Reading fixed now: K or more failed evaluations in a row, with no pass, is outside what the rule did in 95 % of its own
history — stop buying evaluations and re-examine. Also printed: the same for chains whose first evaluation starts from NOW; the
longest run of losing taken flags and the 95th percentile of losing flags among any 10 consecutive taken flags.

## 4. Cost of a pass at Lucid Pro 50K (arithmetic on section 1, no judgment)
Fee dollars per passed evaluation = fee ÷ pass rate, at the bootstrap's 5th / 50th / 95th percentile, for a fee of $50 (coupon),
$103.20 (list) — figures from the 2026-10-23 rule check, not re-read today. Other firms are NOT compared here: that was done
(`abk_allfirms.py`, 2026-11-10 launch pick, 2026-11-30 room × size map) and needs fees re-read from each firm before a re-run.

## 5. If the commission on 2 NQ is $5 a contract (measurement, no judgment)
Every evaluation test charges 1.16 points a trade (the MNQ fee 0.91 + 0.25 slip). The bot now trades 2 NQ; its config assumes
$5 a contract = 0.25 point, unmeasured. Printed: the real-calendar pass rates of section 1 with the cost at 0.50 point
(0.25 + 0.25 slip). Not a result until a live NQ fill shows the fee.

VERDICT: PASS n of 2 (states where the filter's gain is REAL) / FAIL 0 of 2. Nothing here changes the bot.
