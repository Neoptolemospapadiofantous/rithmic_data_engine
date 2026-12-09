# Hold days and interval days: the exit by the day's type — pre-registered 2026-12-09 05:05 ET, before any run

Founder 2026-12-09: "what about categorizing days on hold days or interval days for our strategies".
Predicting the day's type BEFORE the open has failed five times (day-type Markov chain, HMM, the VVG classifier, trend-day prediction,
the quant tier list). Using the straightness of the morning as a flag FILTER and for SIZING failed on 2026-12-08. What has not been
tested: reading the type of the day SO FAR at the moment of each flag, and choosing the EXIT by it — hold on a hold-type day, take a
target on an interval-type day.

Type at entry (fixed in advance): path = |price at the flag's entry minute − 09:30 open| ÷ (high − low since 09:30).
  HOLD-type ≥ 0.6 · MIXED 0.3–0.6 · INTERVAL-type < 0.3. Flags entered 09:45 or later (15 minutes to read the day); all flags of
the research list (…/edge_lab_live/flags_abkcfg_trades.csv), re-walked on 1-minute bars with three exits: the rule as it is (own
target, else 15:55), a 2 R target, a 1 R target. Cost 2.25 pts a flag. Periods 2010-19 and 2020-26.

PASS only if BOTH hold in BOTH periods: (1) in the INTERVAL class a target (2 R or 1 R, the same one in both periods) beats the rule
by ≥ 1.0 pt a flag; (2) the switching book (rule on HOLD and MIXED, that target on INTERVAL) has a higher total than the rule everywhere.
Printed: flags and results per class and exit, how often the type at entry matches the type of the finished day, and the same table
for entries from 10:00 and from 10:30 (a later read knows more).
Program research/programs/day_type_exit.py → out/day_type_exit.txt.
