# Arm F gap-side flags — exits / trade management (pre-registered 2026-11-10)

Founder: "test all" (after: take every gap-side flag; which exits?). Program research/programs/flag_exits.py → out/flag_exits.txt.
Written BEFORE the run; not changed after.

## Entries (identical for every variant)
config/abk_flags_config.json (arm F: 1m gap-side wick flags, ≤ 2/day, earnings skipped, base target 2.0 × pole) replayed by
data/flags_forward/wick_flag_replay over data/edge_lab/cache NQ.csv, 2010-07 → 2026-11; ES = the same binary on ES.csv (same
config, untuned). One position at a time (the binary's own rule). An exit can change which later flags fire (a position held
longer blocks a later flag), so variants are compared on ALL their trades AND paired on the entries they share (date, minute, side).

## Variants (replay knobs as implemented in wick_flag_replay.cpp)
- A   base: target 2 × pole (no env)
- T1 / T3 / T4: target 1 / 3 / 4 × pole (EXIT_TGT=1|3|4)
- TR05 / TR1: no target; once the best price since entry is ≥ +1 R, the stop trails 0.5 / 1 R behind it at each 1-minute close
  (TRAIL_R=0.5|1, TRAIL_ARM=1, TRAIL_NOTGT=1)
- BE: stop to the entry once a 1-minute close is ≥ +1 R, target 2 × pole (EXIT_BE=1)
- P50: half off at +1 R, the rest to 2 × pole (SPLIT_FIRST=1)
- TS60 / TS120: flat at the minute close once 60 / 120 minutes passed without a 1-minute close at +1 R (EXIT_TIME=60|120 — the
  binary's time stop; it does not exit a trade that has already reached +1 R)
- EOD: no target, hold to 15:55 (EXIT_TGT=p99999)

## Cost and units
Points per trade per 1 contract; cost $5 per contract = 0.25 pt NQ, 0.10 pt ES. $ = net pts × $20 (NQ) / $50 (ES), 1 contract.
Years = sessions in the period / 252.

## PASS (a variant replaces the base only if ALL hold)
1. 2010-19 NQ: net $/trade and net $/yr above A, and the paired per-trade difference (shared entries) has t ≥ 3;
2. 2020-26 NQ: net $/trade and $/yr ≥ A;
3. 2025-26 NQ: net $/trade and $/yr ≥ A;
4. ES 2010-26: net $/trade above A.
Also reported (prop accounts care): max drawdown of the cumulative 1-contract P&L and the longest losing streak.
A variant that looks too good gets a random-exit-timing twin (exit at a random minute between entry and its actual exit) before
anything is quoted. 11 variants: a t ≥ 3 bar plus three confirmations. A pass is re-run through the Lucid Flex 3/1/3 + ETF EOD
2/1/2 combo (abk_combo.py logic with FLAGS_CSV) and compared on % months paid, net and blowups.
