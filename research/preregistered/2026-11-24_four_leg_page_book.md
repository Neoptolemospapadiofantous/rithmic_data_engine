# The dashboard's four setups as one prop book (pre-registered 2026-11-24, before any run)

Founder, after the gap retest pad was added to /flags: "1-minute flags / 10:00 momentum / Strong-open cascade / Gap retest".
Question: is flags + 10:00 momentum + cascade + gap retest (the weak-day long dropped) better on a prop account than the book in forward test?

Books:
- CURRENT = flags 3 + weak-day 1 + cascade 3 MNQ.
- PAGE4   = flags 3 + cascade 3 + 10:00 momentum m + gap retest m MNQ, m = the whole number 1…6 whose book has the daily closed-P&L
  standard deviation (frame S, all sessions, $2.50) closest to CURRENT's. m − 1 and m + 1 are printed as a sensitivity read only.
The gap retest leg is the plain rule (no 45-minute path gate: that gate is a candidate from 2026-11-24_path_winrate.md and is not used here).
Everything else — legs, minute paths, cost, Lucid Flex 50K account sim, fresh starts, steady state, paired block bootstrap (same seed),
own account, and the verdict rule (BETTER / WORSE / NO DETECTABLE DIFFERENCE) — is research/preregistered/2026-11-24_survivors_book.md
unchanged: the program executes survivors_book.py's own code with only the book list replaced.
Known in advance: the two neighbouring books (PAGE3 without gap retest, S3 without cascade) both ended NO DETECTABLE DIFFERENCE, and
PAGE4 will sit at or above CURRENT's risk even at m = 1 if PAGE3 at m = 1 already matched it.

Program research/programs/four_leg_page_book.py → out/four_leg_page_book.txt. One run. No rule changes after the run.

## Result 2026-11-24 (after the run; rules unchanged) — out/four_leg_page_book.txt
Run by hand at 15:26 ET on the founder's word ("run backtests"); research_run.sh would have refused until 16:30.
**PAGE4 NO DETECTABLE DIFFERENCE than CURRENT.** Engine check exact ($0.000000 both frames). Equal-risk size by the rule: m = 1
(daily sd $1,167 vs CURRENT $1,081) → flags 3 / 10:00 1 / cascade 3 / gap retest 1.
Lucid Flex 50K, fresh starts, frame S, 252 sessions — P(net > 0) / median net / median sessions to the first payout:
- 2010-19: CURRENT 50 % / +$110 / 252 · PAGE4 66 % / +$914 / 169
- 2020-26: CURRENT 60 % / +$1,076 / 212 · PAGE4 82 % / +$6,516 / 135
- 2024-26: CURRENT 100 % / +$6,395 / 129 · PAGE4 85 % / +$6,717 / 109 (95 overlapping starts on one path)
Bootstrap 2020-26: PAGE4 − CURRENT +$1,019 / yr (5-95 %: −2,511 … +4,392), better in 69 % of resamples → the 5th percentile is
below 0, so the rule gives no difference. Steady state 2020-26: PAGE4 +$6,797 / yr, 4.1 payouts, 8.5 blown vs CURRENT +$3,414, 2.3, 9.1.
Real dollars (frame U) agree less: 2024-26 PAGE4 77 % / +$1,398 vs CURRENT 83 % / +$6,798. Own account: same net, deeper drawdown
(−$11,777 vs −$8,489 over 2020-26).
Reading: PAGE4 leans better in the rescaled frame and in 2 of 3 periods but not beyond noise, and it is worse in 2024-26 on both
frames' P(net > 0). No reason to change the dry book.
