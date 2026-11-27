# Arm F flags — SHORT time stops (pre-registered 2026-11-10)

Why: the 2026-11-10 audit found flag_exits' 60/120-min time stops never fired (trades resolve sooner), so "time stops don't
help" was untested. Program research/programs/flag_time_stop_short.py → out/flag_time_stop_short.txt. Written before the run;
never edited after (dated addenda only).

## Trades
Arm F as deployed: config/abk_flags_config.json replayed by data/flags_forward/wick_flag_replay over 1m NQ 2010-07 → 2026-11
(and the same binary on the ES cache). Same entries in every variant.

## Variants (N = 5, 10, 15, 30 minutes after the entry bar)
- CTS-N (the binary's own EXIT_TIME=N): flat at a 1-minute close N minutes after entry IF no 1-minute close has yet reached +1 R.
- PTS-N (plain): flat at the close of the bar N minutes after the entry bar whatever the P&L, unless stop / target came first.
  Re-sim on 1m RTH bars (data/edge_lab/cache): entry bar — stop counts if the bar CLOSES beyond it, target if the close is beyond
  it; later bars stop first, then target (conservative); flat at the 15:55 close. The same re-sim is run for the base and its
  exit reasons are compared with the binary's (must match ≥ 99 %); PTS variants are judged against the RE-SIM base.
- Base = 2 × pole target, stop 1 tick past the wick (arm F).

## Measures
Net R per trade (R = |entry − stop|, $5 / contract = 0.25 NQ pt, 0.10 ES pt), $ per 1 contract and $/yr, win rate, worst
drawdown; periods NQ 2010-19 / 2020-26 / 2025-26, ES 2010-26. Paired per-trade difference vs base, t.

## PASS (to replace the base; all must hold)
Net R/trade AND $/yr above base in NQ 2010-19 with paired t ≥ 3; ≥ base in 2020-26 and in 2025-26; ES ≥ base.
8 variants → a lone pass with t barely ≥ 3 is noted as possible chance.
