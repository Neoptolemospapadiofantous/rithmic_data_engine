# Evaluation: the stop cap in ATR units instead of 30 points (2026-11-30)

Founder 2026-11-30, after group D showed the 30-pt stop cap now skips 33 % of flags (0–6 % in 2022–24) because stops grew with the
daily range: "test the cap in ATR units".

Program research/programs/eval_cap_atr.py → out/eval_cap_atr.txt. It runs the shared code of eval_abc.py (bars, paths, the
evaluation, the judge) with ONE change: the fixed skip `stop > 30 pts` becomes a per-flag cap. Live list `flags_abkcfg_trades.csv`;
live rule: NY 1-minute flags, gap side, ≤ 2 a day (a skipped flag uses a slot), 20 MNQ, pass exit +1.5 pts, day flatten −$1,100,
$2,000 end-of-day trailing room, target +$3,000. Starts MAIN 2021-11-26 → 2025-10-31, RECENT 2025-11-03 → 2026-09-30. LIVE (30 pts)
must reproduce 52 % / 48 % within 1.5 points, else INVALID. ATR = mean high−low of the prior 14 NY sessions (known before the open).
For scale: 30 pts = 0.10 ATR at ATR 300 and 0.073 ATR at ATR 413 (2026); the mean stop is 0.054–0.066 ATR in every year.

## Judged (8)

- Skip a flag whose stop is over k × ATR, 20 MNQ: k = 0.06, 0.08, 0.10, 0.12, 0.15.
- The same cap with the size cut on a wide stop so the stop risks at most $1,000 (MNQ = min(20, floor(1000 ÷ (stop × $2)))):
  k = 0.10, 0.12, 0.15.

Reported, not judged: no cap at all (20 MNQ); the share of flags each cap skips, both periods. With the −$1,100 day flatten a stop
wider than ~27 pts at 20 MNQ is cut by the day limit before it is reached — the model applies that, as live.

## Decision rule, fixed before the run

RECOMMENDED only if ALL hold: pass rate ≥ LIVE + 5 points on MAIN and on RECENT; median sessions to pass ≤ LIVE + 5; pass rate ≥ LIVE
in at least 4 of the 5 start years 2022–2026.

VERDICT: PASS n of 8 / FAIL 0 of 8. A RECOMMENDED variant is a candidate for a forward check, not a config change. (Stop caps in
points were closed on 2026-11-29; this is the same question in ATR units.)
