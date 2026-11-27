# All flags on the early direction, with a trail (pre-registered 2026-11-10)

Founder: "so we wait for first 20 minutes then trade the direction All flags" → "with trail".
Follows research/preregistered/2026-11-10_allflags_after10.md (FAIL: all-flags entries on the 10:00 side ≈ random same-side
entries; 2× pole target). Program: research/programs/allflags_0950_trail.py → out/allflags_0950_trail.txt. Written BEFORE the run,
not changed after (dated addenda only).

## Same as the parent test
- Data: 1m NQ and ES, data/edge_lab/cache, 2010-07 → 2026-11, RTH 09:30-15:59 ET; ATR = mean of the last 14 RTH ranges.
- Flags: the /flags "all flags" detector (bot frontend/src/lib/flags.ts `detectAll`), the port in allflags_after10.py `detect_all`,
  unchanged. Entry = stop order past the pause extreme (fill = max(entry, bar open)), stop = detectAll's stop, one position at a time.
- Direction gates (allflags_after10.py `direction`, the 2026-10-18 path-direction rules): D0 = gap side (|gap| ≥ 0.1 ATR);
  D1 = D0 and path eff = |close − 09:30 open| / max(range so far, 1) ≥ 0.55 with price on the gap side; D2 = D1 and the 45-min
  momentum side, VWAP side and move since open all agree. Flags are taken only on the gate's side.
- $5 per contract (NQ 0.25 pt, ES 0.10 pt), results per 1 contract in $ and R (R = entry − initial stop).

## New
- Direction time T: the 09:49 bar close (20 minutes, the founder's rule) and the 09:59 close (comparison). Entries from T.
- Windows: entries T → 11:30 (W1, primary) and T → 15:30 (W2). Flat 15:55 (minute 384 close).
- Charts: 1m primary, 3m reported.
- Exits (fixed list):
  (a) target 2 × pole (base, as the parent test);
  (b) trail 0.5 R behind the best price since entry, updated at each 1-minute close, no target (the session-book `wf_trail_r 0.5` rule);
  (c) the same with 1 R;
  (d) trail 0.5 R that starts only once price has gone +1 R;
  (e) target 2 × pole plus (d).
  Trail mechanics: on each bar the current stop is checked first (exit at the stop, or at the bar open if it gapped through), then
  the target; at the bar's close best = max(best, bar high) and, once active, stop = max(stop, best − k·R) — applied from the next bar.
- Daily caps: none; ≤ 2 trades; stop after 2 winners. Every variant also stops after 3 losing trades in the day.
- Cells: 3 gates × 2 times × 2 windows × 2 charts × 5 exits × 3 caps = 360 per market.

## Controls
- Random same-side entries: on each day the cell traded, the same number of entries at random 1m closes in [T, window end), the
  same exit rule with the same per-trade risk and pole as the flag trades (in order), the same caps; 200 seeds. Run for the
  primary cell and for every cell that clears the PASS rules 1-3 below.
- Arm F as deployed (out/flags_abkcfg_trades.csv, ES: flags_abkcfg_trades_ES.csv) for the combined book.
- Look-ahead: the direction uses bars ≤ T only; flags enter only on their break bar or later; a shuffled-direction run (side drawn
  at random per day) must lose its edge.

## Primary cell (decided now)
D1 at 09:50, 1m, W1, exit (b) trail 0.5 R, cap "stop after 2 winners".

## PASS (all must hold for a cell)
1. NQ net R/trade > 0 and net $/yr > 0 in 2010-19, 2020-26 and 2025-26;
2. t ≥ 3 (per-trade $) in 2010-19;
3. ES 2010-26 net $/yr ≥ 0;
4. beats the random same-side control: flag $/trade above the control's in ≥ 90 % of the 200 runs, in each NQ period;
5. to ADD to arm F: the combined book adds net $/yr in every NQ period and the worst drawdown grows ≤ 25 %.
With 360 cells per market a few will clear 1-3 by chance; a lone pass among many is flagged as likely chance, not a result.
