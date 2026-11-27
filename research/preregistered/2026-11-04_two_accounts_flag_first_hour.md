# 2026-11-04 — Two accounts, the 5-minute trend flag, traded only in the first hour (09:30-10:30 ET)

Founder: "before we build this, what about 2 accounts, flag set up, but only trade within the first [hour] of the market". Written before
the run. Read-only. Program `research/programs/two_accounts_flag.py` (account model = lottery_accounts.py: Lucid Flex 50K, $45.15, 4 attempts
per slot, accounts a week apart; plan sizes eval 3 MNQ / funded 2 MNQ).

Flag leg = readiness `flag5_trend` walk-forward trades (data/readiness/all/reports/flag5_trend__full.wf_trades.csv; RESEARCH-READY, but its
2025-26 holdout was PF 0.83). "First hour" = entry at or before 10:30 ET. Trade-level read first: n/yr, mean $/MNQ, PF by period, all-day
vs first hour.

Pairs of accounts: 2 × M (plan) · 2 × flag all day · 2 × flag first hour · M + flag first hour. Funded leg: gap retest 0.75 R (plan) and,
for the flag pairs, also the flag first hour at 2 MNQ. Reads as rotation_lineups (2 accounts: any paid ≤ 2/3/6 months, none, median net),
half edge + zero edge, 2019-24 / 2025-26.

Decision: the flag pair is worth a dry run only if it beats 2 × M on ≤3-month odds AND none-paid at half edge in BOTH periods and the gain
is larger than at zero edge.

## Results
(appended after the run)
Run 2026-11-04 ~12:50 ET (out/two_accounts_flag.txt). Founder added mid-run: "check for 1m-5m flags" (trade-level read, inline).

Trade level ($ per MNQ, net): 5-min flag FIRST HOUR +$18.6 / +$58.5 / +$25.6 (2011-18 / 2019-24 / 2025-26), PF 1.20 / 1.66 / 1.41 — the
best-holding flag cut — but only **5-8 trades a year**. All-day 5-min flag: +$40.8 in 2019-24 but −$10.1 (PF 0.86) in 2025-26.
1-min flag (flag1m_ny): all day −$28 / +$17 / −$28; first hour −$53 / +$21 / −$8 — loses. 1-min Globex flag loses everywhere.
2-min and 3-min (2026-11-01_flags_2_3m_confluence.md): 2m noise; 3m "early window" +10.4 pts 2010-24 but −10.2 in 2025-26.
Accounts (half edge): 2 × flag first hour **never pays** (0 %, none paid 100 % in both periods) — 7 trades a year at 3 MNQ ≈ $1.2k a year
cannot reach the $3,000 target within 12 months. 2 × flag all day: ≤3 months 3 %, none 44 % (2019-24), 100 % none in 2025-26.
M + flag first hour: 34 % / 33 % none vs 2 × M 36 % / 26 % — the flag account just idles. **FAIL.** The first-hour 5-min flag is a good
trade that fires too rarely to carry an account; it belongs inside a book (it already overlaps the morning legs), not alone.
