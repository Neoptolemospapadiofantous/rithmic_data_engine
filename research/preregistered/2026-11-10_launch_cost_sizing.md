# Launch accounts — cost stress, eval/funded sizing, volatility sizing (pre-registered 2026-11-10)

Founder 2026-11-10 "test all" (round 3, part B). Program research/programs/launch_cost_sizing.py → out/launch_cost_sizing.txt.
Written BEFORE the run; never edited after (dated addenda only).

## Engine (unchanged from launch_real_limits.py)
MODE=path, FLAGS_CSV=flags_abkcfg_trades.csv (config/abk_flags_config.json replayed by the current wick_flag_replay), legs at today's
ATR (ANOW), $5/contract cost unscaled, deployed per-leg daily flattens (Lucid flags −1300 / weak −1500 / cascade −1200; ETF −850 /
−1500 / −800), Lucid Flex 50K rules as in abk_monthly_firms.py, ETF EOD 50K real rules (sim_etf_real). Base = Lucid "variant 4" +
ETF "variant 3" of launch_real_limits.py (combo 62 / 71 / 67 % of months). Periods 2010-19 / 2020-26 / 2025-26.

## (1) Cost stress
Extra slippage of k = 1 and k = 2 MNQ ticks (0.25 pt = $0.50 per contract per tick) on every ENTRY and every NON-TARGET EXIT of
every leg (stop exits, time / end-of-day exits; targets are resting limit orders and get none): flags = 1 entry + 1 exit unless the
replay's reason is 'target'; cascade = entry + exit unless its result is the +0.75 ATR target; weak-day = entry + exit. Charged in
dollars, unscaled, on the closed P&L and on every minute of the open path. Per-leg flattens unchanged.
PASS "plan survives": combo ≥ 50 % of months paid AND net > 0 in all three periods at k = 2.

## (2) Evaluation vs funded sizing (Lucid Flex 50K only)
Separate sizes in the evaluation and the funded phase (sim identical otherwise). Integer MNQ sizes fixed now:
- base: eval 3/1/3, funded 3/1/3
- E×1.5: eval 5/2/5 (4.5 and 1.5 rounded half-up), funded 3/1/3
- E×2: eval 6/2/6, funded 3/1/3
- F×0.67: eval 3/1/3, funded 2/1/2
Per-leg flatten limits scale with each leg's size ratio to 3/1/3. Metrics: % months paid, payouts/yr, blowups/yr, net $/yr, eval fees/yr
($80.5 per evaluation), median sessions to the first payout from a fresh start (a new account opened at every 5th session; share with
no payout within 252 sessions also shown). PASS: a variant beats the base on % months paid in all three periods AND blowups/yr ≤ 1.25 ×
the base in each.

## (3) Volatility sizing
The base sim divides every day by its own ATR14 (points × ANOW / ATR14), which already is perfect volatility sizing; it cannot compare
fixed against volatility-scaled contracts. So both sides of this test normalise only the PRICE LEVEL, by a slow ATR = the mean of the
prior 250 sessions' ATR14 (known before the open):
- FIXED: contracts as deployed (3/1/3, 2/1/2), points × ANOW / ATR250 (day-to-day volatility left in).
- VOL: contracts per leg per day = max(1, round(q × ATR250 / ATR14)), capped at 40 MNQ (4 minis), same point scaling.
ATR_ref = ANOW, the ATR the deployed sizes were set at (printed). Per-leg flatten limits stay in dollars (as in the configs).
PASS: VOL beats FIXED on % months paid AND has fewer or equal blowups/yr in all three periods, for the combo.
