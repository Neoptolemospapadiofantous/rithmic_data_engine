# Trail-fill audit — which earlier results used the optimistic fill, and the one re-run that matters (2026-11-28, before the re-run)

Founder 2026-11-28: "do 1 and 2" (2 = check the other trail simulations for the bug found in wick_flag_replay: a stop moved at a bar's
close and already passed by the next bar's open was filled at the stop price instead of the open).

## Audit (read from the code, nothing run)
- `src/research/edge_lab.hpp` simulate_managed (every edge_lab list: gap retest, cascade, 10:00 scale-out with break-even, …): a moved stop
  applies from the next bar and "a bar that opens through the stop fills at its open" — HONEST. No re-run.
- The executor (dry books, live): exits at the market on the move — honest by construction.
- Python re-simulations that fill a moved stop at the stop price (+ a fixed slippage) even when the next bar opened past it:
  gor_trail_drawdown.py (2026-11-24, T2 PASS candidate), m10_runner_trail.py (FAIL), flag_be_levels.py (FAIL), level_skip_trail.py (FAIL),
  and the earlier flag trail programs (flag_trail_variants, flag_exits, allflags_0950_trail, flag_volume_rtrail, sess_news_skip — FAIL or
  feeding the session books, already re-run today). `timing_exits.py` fills at the open — honest.
- An honest fill can only lower a trail / break-even result. So every FAIL above stays a FAIL; only a PASS can change.

## The one re-run: gor_trail_drawdown T2 (the only PASS among them)
Program `research/programs/gor_trail_drawdown_honest.py` = `gor_trail_drawdown.py` unchanged except the fill: for a bar after the entry
bar, when the stop has moved (stop > −R) and the bar's OPEN is already at or past it, the exit is the open − the same 2-tick slippage.
Same lists, data, arms, periods and the same verdict rules (D drawdown smaller in all 3 periods, B bootstrap ≥ 80 %, P net positive and
≥ 50 % of base, M ES confirms). Output `out/gor_trail_drawdown_honest.txt`. One run. The 2026-11-24 result is replaced by this one.
