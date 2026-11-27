# Arm F gap-side flags — a skip filter known at entry (pre-registered 2026-11-10)

Founder: "test all" (after levels / next candle / reversal zones failed): which flags to skip.
Program: research/programs/flag_skip_filter.py → out/flag_skip_filter.txt. Written BEFORE the run; not changed after.

## Trades
config/abk_flags_config.json replayed by data/flags_forward/wick_flag_replay with FEAT=1 on the edge_lab 1m cache,
2010-07-01 → 2026-11-10: NQ 3,068 trades (identical to out/flags_abkcfg_trades.csv), ES 2,647 trades (same rule on ES.csv).
Net per trade = 1 contract, $5 cost: NQ pts × 20 − 5, ES pts × 50 − 5.

## Features (entry-time information only)
ATR = mean of the prior 14 RTH sessions' high − low (09:30-16:00 ET), today excluded. dir = +1 long, −1 short.
1. POLE    pole points / ATR (pole = |target − entry| / 2, target = 2 × pole)
2. PULL    pullback depth as a fraction of the pole (replay feature `pull`)
3. FLAGB   bars in the flag (replay feature `flag_bars`)
4. MINS    minutes from 09:30 to the entry
5. RANGE   RTH high − low from 09:30 to the minute before the entry / ATR
6. MOVE    (entry − 09:30 open) × dir / ATR (with the trade > 0, against < 0)
7. GAP     |09:30 open − prior RTH close| / ATR
8. VIX     prior VIX close (data/regime/VIX_History.csv, last date < trade date)
9. NTH     flag number of the day (1st vs 2nd) — two groups instead of terciles
10. VWAP   (entry − RTH VWAP up to the minute before the entry) × dir / ATR

## Rule
Tercile cut points per feature from NQ 2010-07 → 2019-12 only. The tercile with the lowest NQ 2010-19 mean net/trade is "worst";
the filter skips it. The same cut points and the same tercile are applied to every later period and to ES.

## PASS (all must hold, per feature)
1. NQ 2010-19: kept mean > all mean AND total $/yr up (skipped tercile sums < 0), Welch t (kept vs skipped) ≥ 3;
2. NQ 2020-26: kept mean > all mean and total $/yr up;
3. NQ 2025-26: change in mean and in total ≥ 0;
4. ES 2010-26: kept mean > all mean and total up;
5. the skipped tercile holds ≤ 30 % of NQ's top-decile winners (all years) — the edge lives in rare big winners.
10 features → ~0-1 t ≥ 2 by chance; t ≥ 3 plus four confirmations is the bar. A pass is re-run through the Lucid Flex 50K 3/1/3 +
ETF EOD 50K 2/1/2 combo (abk_combo.py, FLAGS_CSV) and compared with the unfiltered list.
