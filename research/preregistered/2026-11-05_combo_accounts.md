# 2026-11-05 — Flags + Book M in the same accounts, Tradeify pipeline (written before the run)

Founder: "test all with what we have". Read-only; research/programs/combo_accounts.py → out/combo_accounts.txt.
BOOK M = the first signal of the day among the readiness walk-forward trade lists pdm_gap, pdm_mom, so_cascade, weak_day_long
(data/readiness/all/reports/*__full.wf_trades.csv). R per trade = (gross pts − today's cost) / stop; weak_day_long has no stop →
its R unit is 0.25 × its ATR (stated). Cost "today": (1.36 + 0.5 when stopped) pts × ATR / 400. FLAGS = package P3 (0.10 ATR floor +
drop non-A after 10:00 + skip earnings, measured move). COMBO = Book M's trade + every P3 flag not overlapping Book M's position.
Risk = (balance − floor) / 12 between $60 and $400 (the 2026-11-05 A1 sizing) and, for comparison, fixed $165.
Tested: (1) funded-only and full (evaluation + funded) clocks on Tradeify Select Flex 50K and Lucid Pro 50K for FLAGS / BOOK M / COMBO;
(2) PIPELINES like 2026-11-05_flag_round3.md — a new evaluation every Monday while < 5 are open (Tradeify $85 at the 50 % discount,
Lucid $50), every account trading the same book, 6-month horizon, starts every 20 sessions 2019 → 2026-04: evaluations bought /
passed, funded blown, first payout within 3 / 6 months, payouts and net after 6 months. Lucid evaluations also with the one-bullet
sprint (first flag, as in round 3). Not judged; it is the arithmetic for the founder's choice. The options-expiry skip was already
tested in round 3 (F7: +0.01 / +0.03 / +0.02 R, random 79 / 84 / 73 %, 11/17 years — fail) and is not re-run.
