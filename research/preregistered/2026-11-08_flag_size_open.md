# Size the 1m gap-side flag by the opening and overnight range (2026-11-08)

Founder: "sure lets do that" — after the finding that a large opening 15-min range is the only pre-trade read that sorts flag R in
both periods, and that a big overnight range sends flag R to ≈ 0.

Trades: arm D 1m only (wf_tfs "1", 09:45-11:00, pole target), wick_flag_replay 2010-07 → 2026-11-06; R = (pts − 0.25) / risk.
Inputs (known by 09:45, each divided by its own trailing 60-session median, no look-ahead): OR15 = 09:30-09:45 range / price;
ON = overnight (18:00 → 09:30) range / price. Tercile cut points from DISCOVERY 2010-08 → 2019-12, frozen for CONFIRMATION 2020-26.
Variants (3, Holm over 3):
  S1 half size when OR15 is in the bottom third
  S2 half size when ON is in the top third
  S3 half size when either (S1 or S2)
Size = 1 otherwise. Compared at EQUAL average size (weights rescaled to mean 1 per period), so a rule cannot win by trading less:
  per-trade difference d = (w / mean w − 1) × R; paired t on d; also daily-P&L Sharpe and max drawdown in R at equal average size.
PASS: d > 0 in both periods, confirmation t ≥ 2 (Holm), drawdown not worse.
