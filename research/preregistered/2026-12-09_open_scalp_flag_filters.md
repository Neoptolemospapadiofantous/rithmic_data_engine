# The 09:30–10:00 long scalp with the flag bot's filters — pre-registered 2026-12-09 05:50 ET, before any run

Founder 2026-12-09: "and also test with filters we have for the flags as well."
The setup is the one of research/preregistered/2026-12-09_open_scalp_limit.md (long, 09:30–10:00, close above EMA 20 by 1 ATR, straight,
above the 18:00 VWAP + 1 SD, busy bar; target = stop = 1.5 × ATR14(1m); out after 30 minutes). The filters are the live evaluation bot's,
exactly as configured (config/lucidpro_eval_flags_config.json), none tuned here:
  G  gap side      long only when the 09:30 open is above the prior regular-session close (wf_gap)
  S  small gap     |gap| under the session's limit (research/programs/gap_limit.py --source cache: 250-session median of gap ÷ ATR14 × ATR14)
  N  news / expiry not a mega-cap earnings, CPI or Fed day, not monthly expiry week (wf_skip_news, the four files)
Sample: NQ 1-minute bars 2010-07 → 2026-12, one position at a time, entry at the next minute's open, stop before target in a bar.
Cost 1.06 points a trade = the ask's measured distance from the signal close on the tape (0.77) + the 0.288-pt fee. Results in R
(÷ the stop) as well as points, because the stop was 3 points in 2012 and 28 in 2026. Periods 2010-19 and 2020-26.

Judged: ALL (G + S + N together, the bot's real gate). PASS only if in BOTH periods its mean is above zero with t ≥ 2.0 on daily sums
AND above the unfiltered setup's mean. Each filter alone and each pair are printed, not judged (seven extra looks).
Also printed (descriptive): the same gates on the tape-filled trades of 2023-03 → 2026-03 (market, bid-join, pullback).
Program research/programs/open_scalp_flag_filters.py → out/open_scalp_flag_filters.txt.
