# Sizing the evaluation's flags by the straight-path tag — pre-registered 2026-12-08, before any run

Founder 2026-12-08: "test that yes" (straight-path flags at 2 NQ, the rest at 1 NQ, on the evaluation pass rate).
The tag (calm_ema_flags.py STRAIGHT, walk-forward top quarter of the previous 250 flags) FAILED its registered test (0 of 16) and is
only present 2020-26; the 90-minute window was picked after seeing results. This test is on those same years: a pass = a candidate for
the forward record's verdict, NOT a rule to switch on.

Flags: live list `edge_lab_live/flags_abkcfg_trades.csv` with the live bot's filters applied to the list (entry ≤ 11:00, stop ≤ 40
points, small-gap day, not expiry week, not a Fed day; ≤ 2 flags a day as listed). Flags without a tag (first 250, missing bars) = REST.
Evaluation: Lucid Pro 50K from a fresh start (+$3,000 target, $2,000 end-of-day trailing, locks at +$100, daily loss limit $1,200 — the
day stops there and is booked at −$1,200), trade by trade, passes the moment the closed balance reaches the target. $5 a contract +
1 tick slippage (2 ticks as a check). No price paths: a flag whose stop is over 30 points at 2 NQ is booked at its listed result unless
the day reaches the limit — the same for every variant. Starts: every session 2020-01-02 → 2026-06-30; an attempt not finished in 120
sessions is left out. Eras: starts 2020-22 and 2023-26.

BASE = every flag at 2 NQ. Variants (4 judged):
- A90: STRAIGHT (90 min) 2 NQ, REST 1 NQ      - B90: STRAIGHT (90 min) 2 NQ, REST skipped
- A30: STRAIGHT (30 min) 2 NQ, REST 1 NQ      - B30: STRAIGHT (30 min) 2 NQ, REST skipped

## Judged: a variant PASSES only if ALL hold
1. pass rate higher than BASE by ≥ 5 points over all starts;
2. higher than BASE in both eras;
3. higher than BASE at 2 ticks slippage;
4. higher than 95 % of 200 controls in which the same number of flags per year carry the tag at random (shows the tag does the work,
   not simply trading smaller);
5. median sessions to a pass not more than double BASE's.
Printed, not judged: failed and unfinished shares, the unfiltered list, expected evaluations per pass.

VERDICT: PASS n of 4 / FAIL. Program research/programs/straight_size_eval.py → out/straight_size_eval.txt. Read-only; nothing changes the bot.

## Addendum 2026-12-08, after the FAIL 0 of 4 and before this run
Founder: "we want to enable that I think its good" (B90: only STRAIGHT-90 flags, 2 NQ). One check before any build: the live account is
not at a fresh start (balance −$220.00, level −$1,182.20, room $962.20). Same program, attempts started from that state: BASE against
B90, pass rate all starts / both eras / 2 ticks, and the 200 random-tag controls. Printed, not a new verdict. Appended to the output.
