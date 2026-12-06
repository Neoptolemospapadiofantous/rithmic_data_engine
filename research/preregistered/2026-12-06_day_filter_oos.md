# The day filter on the years it was not chosen on (2011-07 → 2021-10) — pre-registered 2026-12-06, before any run

The day filter (small gap AND not expiry week) went live on 2026-12-06. It was found on 2026-11-30 and re-tested on 2026-12-06,
both times on evaluation starts from 2021-11-26 on. The flag list reaches back to 2010-07, so 2011-07 → 2021-10 is data the filter
has never been judged on. This is its out-of-sample test.

Flag list `edge_lab_live/flags_abkcfg_trades.csv`; day features from the full NQ bar cache with the definitions of
research/programs/gap_limit.py (the file the bot reads). Evaluation = the list-based Lucid Pro 50K model of the dashboard's Stages
page (ui/routers/stages.py `evaluations` rules: $40 a point, the pipeline's costs, skip a stop over 40 points, day cut −$1,200,
pass at +$3,000, fail at the end-of-day trailing level, lock at +$100). One evaluation starts on every flag day of the period; with
the filter an attempt simply does not trade the other days. Program research/programs/day_filter_oos.py → out/day_filter_oos.txt.

Judged, two periods: 2011-07 → 2016-12 and 2017-01 → 2021-10.
CONFIRMED only if in BOTH periods: pass rate with the filter ≥ every-day pass rate + 5 points, AND above the 95th percentile of 200
random day sets of the same size. Printed: pass rates, median flag days to pass, and the mean net R of flags on filter days against
the rest, with each half of the filter alone.

VERDICT: CONFIRMED / NOT CONFIRMED. If not confirmed, say so plainly: the live bot is then running a filter supported only by the
years it was chosen on.
