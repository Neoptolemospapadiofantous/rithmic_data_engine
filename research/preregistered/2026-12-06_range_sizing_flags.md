# Flags sized by a forecast of the day's range — pre-registered 2026-12-06, before any run

Founder 2026-12-06: "run the range sizing test on the flags". Background: the ledger's SIZE MODELS row — a walk-forward range
regression lifted an evaluation pass rate from 39 % to 79 % on the weak-day trade (Tradeify rules). Never run on the flags under
the Lucid Pro 50K rules.

## The forecast (known at 09:30, never sees the day itself)
log(NY session range) regressed on: log prior-session range, log mean range of the last 5 and of the last 22 sessions, |opening
gap| ÷ ATR14, log overnight range (18:00 → 09:29), log prior VIX close. Ridge (alpha 1.0, standardised inputs), refit at the start
of every calendar year on all sessions before it; the first forecast year is 2014. Printed: out-of-sample correlation with the
real range, and the real range by forecast fifth.
REL = the day's forecast ÷ the median forecast of the training years (1.0 = a normal day).

## The evaluation
The list-based Lucid Pro 50K model of day_filter_oos.py (flag list `flags_abkcfg_trades.csv`, the pipeline's costs, day cut
−$1,200, pass +$3,000, end-of-day trailing level, one evaluation started on every flag day). BASE = $40 a point on every flag,
skip a stop over 40 points.

## Judged: 4 variants against BASE
- V1 smaller on big days: $ a point = 40 ÷ REL, kept between 20 and 60 (constant dollar risk across days).
- V2 skip big days: no flags when the forecast is in the top third of the training forecasts.
- V3 bigger on big days: $ a point = 40 × REL, kept between 20 and 60.
- V4 stop limit in range units: skip a flag whose stop is over 40 × REL points (at $40 a point).
Periods: 2014-01 → 2017-12, 2018-01 → 2021-10, 2021-11 → 2026-09.
RECOMMENDED only if the pass rate is ≥ BASE + 5 points in ALL THREE periods. Printed: pass rate, median flag days to pass, and the
net R per flag by forecast third (does the flag edge depend on the forecast at all).

VERDICT: PASS n of 4 / FAIL. Program research/programs/range_sizing_flags.py → out/range_sizing_flags.txt. Nothing changes the bot.
