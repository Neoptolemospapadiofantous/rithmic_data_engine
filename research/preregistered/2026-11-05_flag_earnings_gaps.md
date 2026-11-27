# 2026-11-05 — Gap-side flags on mega-cap earnings mornings (written before the run)

Founder: "are there any fundamentals that can increase our edge" → "worth testing". Idea: NQ is heavily weighted to seven companies;
a gap caused by one of them reporting is new information and may run further than an ordinary overnight drift, so gap-side flags on
those mornings may earn more (or, if the gap is already the whole move, less). ONE question, one test, then stop. Read-only;
research/programs/flag_earnings.py. Counts as one more search against the gap-side rule (2026-11-05_flag_deflated_sharpe.md); it
cannot rescue the rule's backtest figure, only say whether earnings mornings differ.

## Data
- Trades: the gap-side rule s_wick_t_1_x_0 (the replay the PBO and DSR tests used, 1,445 trades 2010-07 → 2026-10), net R per trade
  on its own stop at today's cost (same formula as flag_pbo.py / flag_dsr.py).
- Earnings: research/programs/inputs_earnings/megacap_earnings_edgar.csv, built 2026-11-05 from SEC EDGAR 8-K filings with item 2.02
  (results of operations) for AAPL, MSFT, AMZN, META, GOOGL (incl. Google Inc. before 2015), TSLA, NVDA; acceptance time in ET
  mapped to the NQ session it reaches (after 16:00 → next session, before 09:30 → same session). Tesla's delivery reports are filed
  under the same item and are kept (they move the stock too).
- EARNINGS SESSION = a session reached by at least one filing timed after_close or before_open (the 5 during-RTH filings are not
  counted: they cannot cause the 09:30 gap). Known before the open, so no look-ahead.

## Test
E = gap-side trades on earnings sessions, O = all other gap-side trades. Statistic: mean net R per trade E − O.
Chance: 5,000 permutations that reassign the earnings label to the same number of sessions within each calendar year (keeping each
session's trades together); two-sided p = share with |diff| ≥ |observed|.
Stability: the same diff in 2010-18 and 2019-26.

## Decision (fixed now)
- EARNINGS BETTER: diff ≥ +0.15 R, p ≤ 0.05, n(E) ≥ 80, diff > 0 in both 2010-18 and 2019-26 → forward-test as a paper variant
  that takes gap-side flags only on earnings sessions (and an "earnings morning" marker on /flags, information only). Not in any arm.
- EARNINGS WORSE: diff ≤ −0.15 R, p ≤ 0.05, n(E) ≥ 80, diff < 0 in both halves → forward-test a paper variant that stands aside on
  earnings sessions. Not in any arm.
- Otherwise NO EFFECT: the idea is closed; the file stays for reference. No further splits (by ticker, by gap size, by the
  reporting stock's own move) will be run on this history.
Also printed, descriptive only and never decisive: n and mean by ticker, trades per year.

## Results
(appended after the run)
Run 2026-11-05 ~13:05 Cyprus as written (research/programs/flag_earnings.py on out/wick_flag_replay_gap_base.csv = the PBO/DSR
s_wick_t_1_x_0 replay, copied into the repo → out/flag_earnings.txt). 382 earnings sessions in the file (2010-07 → 2026-10).
E: 150 gap-side trades on 97 earnings sessions, −0.272 R (t −1.5). O: 1,295 trades on 867 sessions, +0.357 R (t +4.2).
**DIFF −0.630 R**, 2010-18 −0.656 (E n 68), 2019-26 −0.629 (E n 82); permutation within year by session p = 0.018 (null 95% band
−0.49 … +0.55). **Verdict: EARNINGS WORSE** — every registered bar met.
Descriptive only: negative for 6 of 7 reporters (AAPL −0.84 n 26, META −0.68 n 38, NVDA −0.42 n 13, TSLA −0.21 n 46, AMZN −0.13,
GOOGL −0.09), MSFT +0.02 n 46.
Reading: on the morning after a mega-cap report the gap is the news itself; a flag on its side chases a move that has already
happened and stops out more. Caveats: one more search on a rule whose backtest failed the DSR, n(E) = 150, p 0.018 is a single-test
p; the effect is consistent across both halves and six reporters. Next per the rule above: a paper variant that stands aside on
earnings sessions (needs an engine knob and a daily EDGAR refresh; not in any arm).
**AMENDMENT (same day, found while building the engine knob): the first run's labels had a mapping bug.** session_affected was the next
day in the ATR file (research/programs/inputs_20261019/nq_atr_edge_lab.csv), which has gaps — e.g. GOOGL 2010-07-15 16:02 was put on
2010-07-22 instead of 07-16, and most 2026 releases piled onto 2026-10-12 (the 2026-03-20 … 09-18 data gap). Corrected labels = the
engine's own rule (TrendStrategy wf_skip_news: a release from the prior FULL RTH session's 16:00 to this session's 09:30) over every
RTH session in data/edge_lab/cache/NQ.csv → inputs_earnings/earnings_sessions_engine_rule.txt (390 sessions), permutation population
inputs_earnings/nq_rth_sessions.txt. The engine replay of arm D + wf_skip_news equals arm D minus those sessions trade for trade
(2010-26). Re-run, same test, same bars (out/flag_earnings_corrected.txt): E n 146 on 95 sessions −0.250 R, O n 1,299 +0.353 R,
**DIFF −0.603 R**, 2010-18 −0.630, 2019-26 −0.602, p = 0.023 → **still EARNINGS WORSE**. The verdict does not depend on the bug.
Forward test built: paper variant wf_gap_noearn (wf_gap + wf_skip_news), release times refreshed by earnings-refresh.timer.
