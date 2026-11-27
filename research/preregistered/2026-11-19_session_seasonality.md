# Seasonality of the session categories and of the two hand trades (pre-registered 2026-11-19, before the run)
Founder: "now we have each session categorized do we have seasonality?" Program research/programs/session_seasonality.py →
out/session_seasonality.txt. Sessions and day types = session_categories.py (2026-11-11): Asia 18:00-02:00, London 02:00-09:30,
NY 09:30-16:00, NQ 1m 2010-26, types collapsed to TREND / DRIFT / RANGE / REVERSAL. Every session is dated by the NY session it
belongs to (Asia "Monday" = Sunday evening).

Already closed in the ledger (not re-run): calendar DIRECTION anomalies on NQ (turn of month, last day, Friday, pre-holiday, FOMC,
NFP — 2026-11-01, all fail), month-end rebalancing, monthly direction → daily trade (2026-11-11, 0/24), weekday / time skips on
flags (realism_plateau F2, fail), the night's type → NY's type (no link). NOT tested before: whether the session TYPE mix and
the session RANGE depend on the calendar, and the two hand trades by calendar bucket.

Calendar families, all known in advance: WEEKDAY (5) · MONTH (12) · PART OF MONTH (first 3 trading days / last 3 / middle) ·
OPEX WEEK (the week of the third Friday, yes / no).
Per session × family, FIT 2010-19 and JUDGE 2020-26 separately:
- S1 TYPE MIX: chi-square of type × bucket. SEASONAL = p < 0.01 in BOTH periods AND one (bucket, type) share differs from the
  session's base rate by ≥ 4 pp with the same sign in both.
- S2 RANGE: session range ÷ median of that session's previous 20 ranges; Kruskal-Wallis across buckets. SEASONAL = p < 0.01 in
  both AND the highest or the lowest bucket (by median) is the same in both.
- S3 DIRECTION: share of sessions closing above their open, chi-square. SEASONAL = p < 0.01 in both AND one bucket ≥ 4 pp from
  base with the same sign in both.
36 looks (3 sessions × 4 families × 3 measures); at p < 0.01 twice, a false SEASONAL by chance is ≈ 0.004 expected.
- S4 THE HAND TRADES (arm F flags, out/flags_abkcfg_trades.csv; 10:00 momentum, card rule + 0.15 ATR scale-out; net R at $5): mean R
  per bucket, both periods. A bucket is a SKIP only by the 2026-11-10 filter rule (skipped net R < 0 in 2010-19 AND 2020-26, kept >
  all in both, 2025-26 kept ≥ all, kept total ≥ 90 % in 2020-26); a SIZE-UP lead = bucket mean > all in 2010-19, 2020-24 AND
  2025-26 with ≥ 20 trades in each. 44 buckets × 2 trades: about 1-2 size-up leads expected by chance — leads only.
Seasonality found here describes the session; it is not a trade until a rule built on it passes its own test.
