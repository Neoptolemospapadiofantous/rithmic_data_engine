# 2026-11-02 — Test A: leveraged-ETF close rebalance (re-spec) + 08:30 news carried into the open

Written BEFORE any run of the specs below. Founder's "test A" list. Pass = readiness standard **v2 R1-R9**
(docs/readiness_standard.md: no FAIL in R1-R9 = RESEARCH-READY), scored by research/programs/readiness.cpp on edge_lab's
full-history walk-forward trades (specs copied with `.to` removed, as scripts/readiness.sh does). Tool: build-exp/edge_lab
(read-only cache), outputs in the session scratchpad. Nothing is tuned after the run; a fail is a fail.

## Status of what already exists (read before writing this)
- `x23_letf_close_1545` (2026-10-23 X1b): edge_lab's own five gates PASS (oos +3.2 pts, PF 1.44 raw points, 474 trades), but
  the v2 scorecard (data/readiness/all/scorecard.csv, 2026-11-02) says **NOT READY**: R2 FAIL (+0.067 R < 0.08), R9 FAIL
  (t 1.9), R7/R8 WARN (holdout 19 trades). `x23_letf_close_1530` NOT READY (every gate). Neither is re-tuned here.
- 08:30 news: only FILTERS were tested (test_f_news10 = 10:00 releases vs the cascade; exits_news_uncertainty = skip
  CPI/NFP/FOMC days FAIL; 2026-10-19 news-days description: no day type follows the opening move — NFP first 30 min
  reverts). A rule that TRADES the 08:30→09:29 move at the cash open has never been run.

## L — leveraged-ETF rebalance held to the close (new ids; 6 variants)
Why: the LETF/inverse-ETF rebalance trades are executed into the close (MOC, imbalances published 15:50); x23 exited at
15:55, before most of that flow prints. The one structural question: does the edge need the last 5 minutes?
- `ta_letf_1545_close` — x23_letf_close_1545's exact rule (15:45, !rollwin, |px−pc| ≥ p·ATR, with the move, stop 0.15 ATR,
  no target), **flat 15:59** instead of 15:55; p ∈ {0.5, 0.75, 1.0} → 3.
- `ta_letf_1550_close` — the same at 15:50 (the imbalance publication), flat 15:59; p ∈ {0.5, 0.75, 1.0} → 3.
The 15:55-truncated version IS x23_letf_close_1545 (its spec already flats at 15:55); it is reported from its existing v2
report, not re-run as a new idea.

## N — 08:30 releases carried into the cash open (18 variants)
Why: CPI / NFP / PPI print at 08:30 into a thin overnight book; cash-equity participants (funds benchmarked to the open,
MOO orders, ETF creation) can only act from 09:30, so the 08:30→09:29 repricing tends to be extended at the open.
Release days = `cpi || nfp || ppi` (releases.csv, 2010-2026, BLS archive). Move m = px − at(8,30) (px = 09:30 bar open,
i.e. the 08:30→09:29 move). Direction = sign(m). Condition |m| ≥ x·ATR and !rollwin.
- `ta_news_open_2r` — check 09:30, x ∈ {0.1, 0.2, 0.3}, stop k·ATR k ∈ {0.2, 0.3}, target 2 R, flat 11:00 → 6.
- `ta_news_open_hold` — check 09:30, x ∈ {0.1, 0.2, 0.3}, stop k·ATR k ∈ {0.2, 0.3}, no target, flat 12:00 → 6.
- `ta_news_open_1000` — check 09:30, x ∈ {0.1, 0.2, 0.3}, stop 0.25 ATR, no target, flat 10:00 (the opening rush only) → 3.
- `ta_news_0935` — check 09:35 (09:30-09:35 seen), same m and x ∈ {0.1, 0.2, 0.3}, and the first 5 cash minutes did not
  reverse (sign(px − at(9,30)) == sign(m)); stop 0.25 ATR, no target, flat 12:00 → 3.

**Total: 24 variants** (≤ 25). Every spec "symbol":"NQ", confirm ES, "to":"2024-12-31".

## 25K account test (only for RESEARCH-READY ideas, plus x23_letf_close_1545 as requested)
Model: session scratchpad passers.py (today-ATR-scaled points, eval +$1,500 / $1,000 trailing / $600 DLL, funded payout
cycle, $60 per eval). Baseline: eval = pair 4 + cascade 4 + weak-day 4, funded = gap retest 0.75 R 2 MNQ → median first
payout 1.6 mo, 83 % ≤ 3 mo, $2,655/yr. Cases: alone (eval 4 / funded 2); added to the eval on empty days; added to the
funded gap retest on empty days; as a SECOND trade of the day after the first trade's exit (custom merge, stated in the
results). ADD only if it beats the baseline on median first payout AND ≤ 3 mo share without cutting net/yr.


### Post-hoc follow-up, registered AFTER the first run (flagged as such — not a pre-registered test)
All four N specs came out NEGATIVE in-sample on every variant (t −1.2 … −4.3): at the cash open the 08:30 move is FADED, not
continued. The mirror is a hypothesis born from the in-sample data, so it is run as ONE fixed variant and the only test that
counts is the 2025-01 → 2026-10 holdout (net > 0 on ≥ 30 trades, PF ≥ 1.2); its in-sample numbers are reported, not judged.
- `ta_news_fade_1000` — check 09:30, release day, !rollwin, |m| ≥ 0.1 ATR, trade AGAINST sign(m), stop 0.25 ATR, no target,
  flat 10:00. Variants counted: 24 + 1 = 25.

## Results (run 2026-11-02, after everything above) — nothing is RESEARCH-READY
edge_lab full history (`.to` removed), scored by readiness.cpp v2; scratchpad testA1/ (reports, inputs.tsv, score/). Today-cost
net = gross × today's ATR ÷ the day's ATR − today's cost (readiness v2 model), walk-forward 2011-07 → 2024-12; holdout 2025-01 → 2026-10.

| id | wf n (/yr) | win | today net pts | PF (ATR) | t | yrs + | holdout n / net pts | v2 |
|---|---|---|---|---|---|---|---|---|
| x23_letf_close_1545 (flat 15:55, existing) | 455 (34) | 52 % | +1.9 | 1.25 | 1.9 | 5/8 | 19 / +9.7 | NOT READY (R2, R9 FAIL) |
| ta_letf_1545_close (flat 15:59) | 566 (42) | 47 % | −0.8 | 1.09 | 0.8 | 6/11 | 19 / +0.2 | NOT READY (R1-R7, R9 FAIL) |
| ta_letf_1550_close (flat 15:59) | 404 (30) | 48 % | −0.1 | 1.20 | 1.4 | 6/11 | 53 / −8.0 | NOT READY |
| ta_news_open_2r | 64 (5) | 31 % | −19.5 | 0.66 | −1.5 | 4/12 | 4 / −42.6 | NOT READY |
| ta_news_open_hold | 63 (5) | 21 % | −43.3 | 0.33 | −4.1 | 1/12 | 12 / −55.9 | NOT READY |
| ta_news_open_1000 | 58 (4) | 41 % | −15.9 | 0.65 | −1.5 | 2/9 | 8 / −51.1 | NOT READY |
| ta_news_0935 | 30 (2) | 30 % | −29.5 | 0.50 | −1.7 | 2/8 | 0 | NOT READY |
| ta_news_fade_1000 (post-hoc) | 139 (10) | 45 % | +4.0 | 1.22 | 0.9 | 8/13 | 25 / −7.7 (PF 0.80) | holdout test FAILED |

In-sample screen (all variants): every continuation variant negative, t −1.2 … −4.3 (the open fades the 08:30 move — matches
the 2026-10-19 news description). Holding the LETF trade to 15:59 is WORSE than 15:55 (screen −1.0 … −1.9 pts/trade, t ≈ −2):
the last minutes give the move back; moving the executor flatten to 15:59 is not needed and would hurt. x23 itself: screen best
variant +0.03 pts (t 0.03) — its walk-forward +3.2 raw pts rests on 2020-22 (blind net −95).

25K account (passers.py model; x23 run anyway as requested). Second-trade merge = `merge2`: the LETF trade is added after the
day's first trade unless that trade is still open at 15:45 (morning book exit `eod` = held to 15:55 → blocked, 148 of 301 days;
stop/target exits assumed done by 15:45 — exit times are not in e2e_eval.csv; gap retest uses its real exit_epoch, 27 of 243 blocked).

| case | median 1st payout | ≤3 mo | net/yr |
|---|---|---|---|
| baseline (De 4/4/4 → gap retest 2) | 1.6 mo | 83 % | $2,655 |
| x23 alone 4/2 | >12 mo | 8 % | $176 |
| x23 + eval, empty days | 1.6 | 83 % | $2,592 |
| x23 + funded, empty days | 1.6 | 82 % | $2,655 |
| x23 + both, empty days | 1.6 | 80 % | $2,725 |
| x23 2nd-trade leg, eval | 1.6 | 84 % | $2,535 |
| x23 2nd-trade leg, funded | 1.9 | 72 % | $2,390 |
| x23 2nd-trade leg, both | 1.9 | 72 % | $2,530 |
| 15:59 version, best case (2nd leg eval) | 1.6 | 83 % | $2,694 |

Verdict: not added. Neither idea passes R1-R9; x23 changes the 25K plan by noise (±$70/yr, ±3 pts of the ≤3-mo share) when
added, and slows the first payout as a funded second trade. News continuation is closed (it is the wrong sign); the fade is a
post-hoc hypothesis that failed its holdout.
