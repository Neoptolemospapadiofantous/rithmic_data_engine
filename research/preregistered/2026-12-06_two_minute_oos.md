# The 2-minute chart on the years it was not judged on (2011-08 → 2021-10) — pre-registered 2026-12-06, before any run

Founder 2026-12-06: "2 do the test". The 2-minute chart looked better than the live 1-minute chart on evaluation starts from
2021-11 (eval_abc B26: +4 / +19 points; with the day filter +3 / +29, two_more_20261206). Both readings are from the same recent
years. This is the same question on 2011-08 → 2021-10.

Lists: the deployed rule replayed over 2010-07 → 2026-12-02 with `wf_tfs` 1 (= `flags_abkcfg_trades.csv`, byte-checked today) and
with `wf_tfs` 2 (same config, same binary, same bar cache); nothing else differs. Evaluation = the list-based Lucid Pro 50K model
of day_filter_oos.py, unchanged ($40 a point, skip a stop over 40 points, day cut −$1,200, pass +$3,000, end-of-day trailing
level). Program research/programs/two_minute_oos.py → out/two_minute_oos.txt.

Judged, two periods: 2011-08 → 2016-12 and 2017-01 → 2021-10.
CONFIRMED only if in BOTH periods the 2-minute pass rate is ≥ the 1-minute pass rate + 5 points.
Printed, not judged: flags and net R per flag on each chart, median flag days to pass, the same with the day filter, and
2021-11 → 2026-09 for reference.

VERDICT: CONFIRMED / NOT CONFIRMED. Nothing here changes the bot.
