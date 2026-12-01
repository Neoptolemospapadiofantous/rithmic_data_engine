# Evaluation: decisions taken while the flag trade is open (2026-11-30)

Founder 2026-11-30: "taking certain decisions while the market is live. if this happens we trail, if this happens we exit if this
happens we break even. yes we tested each one but have we tested each one under certain conditions" → "test it now" (run in market
hours on the founder's word; the bot is flat and halted for the day).

Tested before: trails and break-even by profit reached, a trail by the kind of flag at entry, half off at +37.5 pts, stops at levels
— all fail on the pass rate. NOT tested: rules that read the STATE of the open trade. That is this test.

Program research/programs/eval_state_rules.py → out/eval_state_rules.txt. Bars, paths, the live list and the parity check are the
code of eval_entry.py (as eval_trail.py uses them). Live rule: NY 1-minute flags, gap side, ≤ 2 a day (a skipped flag uses a slot),
20 MNQ, skip a stop over 30 pts, exit at the flag target or the pass price (+1.5 pts), day flatten −$1,100, $2,000 end-of-day
trailing room, target +$3,000. Starts MAIN 2021-11-26 → 2025-10-31, RECENT 2025-11-03 → 2026-09-30. LIVE must reproduce 52 % / 48 %
within 1.5 points, else INVALID. R = the flag's stop distance. Every rule is read at the close of a 1-minute bar; an "exit" is a
market order filled at the next bar's open (charged like a stop: 1 tick); a moved stop fills at its price, or at the open of a bar
that opens through it. The original stop, the day flatten and the pass exit stay in force in every variant. VWAP = the 09:30
session VWAP from the 1-minute bars.

## Variants (19 judged)

1. Stalling — after the trade has been up ≥ 1 R, no new high for N minutes: exit (N = 5, 10) / start a 0.5 R trail (N = 5, 10).
2. Giving back — after being up ≥ 1 R (and ≥ 2 R), a close at or below half of the peak profit: exit.
3. Slow start — not up 0.5 R at any point within N minutes of the entry: exit (N = 5, 10).
4. Failed break — a close at or below −0.5 R: exit; the entry bar closes below the entry price: exit.
5. Losing VWAP (only when the entry was on the right side of VWAP) — a close on the wrong side: exit; the same only after ≥ 1 R.
6. Clock — still open at 11:30: trail 0.5 R / trail 1 R; still open at 12:00: trail 1 R; open and below the entry at 11:30: exit.
7. Distance to the pass — once a close has covered X of the points the account still needs at the entry, the stop locks half of the
   peak profit (X = 0.50, 0.75); or the stop goes to the entry price (X = 0.50).

Reported for each: net points per flag, share of flags ending positive and ≥ +50 pts (no account, target = the flag's own).

## Decision rule, fixed before the run

RECOMMENDED only if ALL hold: pass rate ≥ LIVE + 5 points on MAIN and on RECENT; median sessions to pass ≤ LIVE + 5; pass rate ≥ LIVE
in at least 4 of the 5 start years 2022–2026.

With 19 variants about one lucky pass is expected; a pass counts for more when its sibling settings are also above LIVE. A
RECOMMENDED variant is a candidate for a forward check, not a config change (the engine has none of these rules today).

VERDICT: PASS n of 19 / FAIL 0 of 19.
