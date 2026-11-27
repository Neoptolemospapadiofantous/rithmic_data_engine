# Winning vs losing gap-side flags (arm D) — 2026-11-08

Founder: "can we identify differences on the winning flags to the losing ones?"

Trades: arm D (config/lucid50flex_flags_gap_config.json) replayed with FEAT=1 (wick_flag_replay, edge_lab NQ cache 2010-07 → 2026-11-06).
R = (points − 0.5 pts cost) / |entry − stop|.

Features, all known at the entry (nothing after it): the 13 engine features (tf, registration minute, pole bars, flag bars, pole ×
bar, pullback, flag range, wick, close position, pole up-share, straightness, VWAP distance, risk × bar), plus entry minute, stop / ATR,
gap / ATR (with the trade side), move since 09:30 / ATR, 60-min move / ATR, range so far / ATR, prior VIX close, VIX 1-day change,
trade number of the day, weekday, side.

Method: cut points (terciles) on DISCOVERY 2010-07 → 2019-12; per feature, top vs bottom tercile mean R (Welch t), Holm over all
features. A difference SURVIVES only if Holm p < 0.05 in discovery AND the same sign with one-sided p < 0.05 in CONFIRMATION
2020-01 → 2026-11 (cut points frozen from discovery). Reported also: winners vs losers standardized difference per feature, both periods.
Known holders checked again: gap side (all arm D trades are gap side), time of day, 60-min move, earnings mornings (separate study).
