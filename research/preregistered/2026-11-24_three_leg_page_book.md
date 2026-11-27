# The dashboard's three setups as one prop book (pre-registered 2026-11-24, before any run)

Founder: "so now we run 1-minute flags / 10:00 momentum / Strong-open cascade" → "yes" (test that three-leg version).
Question: is flags + 10:00 momentum + cascade (the weak-day long dropped) better on a prop account than the book in forward test?

Books:
- CURRENT = flags 3 + weak-day 1 + cascade 3 MNQ.
- PAGE3   = flags 3 + 10:00 momentum m + cascade 3 MNQ, m = the whole number 1…6 whose book has the daily closed-P&L standard
  deviation (frame S, all sessions, $2.50) closest to CURRENT's. m − 1 and m + 1 are printed as a sensitivity read only.
Everything else — legs, minute paths, cost, Lucid Flex 50K account sim, fresh starts, steady state, paired block bootstrap (same seed),
own account, and the verdict rule (BETTER / WORSE / NO DETECTABLE DIFFERENCE) — is research/preregistered/2026-11-24_survivors_book.md
unchanged: the program executes survivors_book.py's own code with only the book list replaced.

Program research/programs/three_leg_page_book.py → out/three_leg_page_book.txt. One run. No rule changes after the run.

## Result 2026-11-24 (after the run; rules unchanged) — out/three_leg_page_book.txt
**NO DETECTABLE DIFFERENCE.** Equal-risk size by the rule: 10:00 momentum 1 MNQ (daily sd $1,081 = CURRENT's).
Lucid Flex 50K fresh starts, frame S — P(net > 0) / median net / median sessions to the first payout:
2010-19 CURRENT 50 % / +$110 / 252 · PAGE3 66 % / +$2,070 / 155;  2020-26 CURRENT 60 % / +$1,076 / 212 · PAGE3 53 % / +$874 / 231;
2024-26 CURRENT 100 % / +$6,395 / 129 · PAGE3 59 % / +$995 / 191. Sensitivity, 10:00 momentum at 2 MNQ: 55 % / 70 % / 96 %.
Bootstrap 2020-26: PAGE3 − CURRENT +$52 a year (5-95 %: −2,764 … +2,710), better in 51 % of resamples.
Own account, real dollars: 2020-26 CURRENT +$18.5k / yr, drawdown $8.5k, worst day −$2,173 · PAGE3 +$16.5k, $10.2k, −$1,532;
2024-26 CURRENT +$26.5k / $8.1k · PAGE3 +$23.1k / $10.2k.
Reading: dropping the weak-day long for the 10:00 trade changes nothing measurable on a prop account. PAGE3 was better in 2010-19 and
worse since 2020; it has a smaller worst day (the weak-day long has no stop) and a deeper drawdown. No reason to switch the dry books.
