# Is a first payout inside 2 months reachable? (pre-registered 2026-11-19)

Founder: "I can wait max 2 months thats it. anything else is just too long."
Program programs/two_month_payout.py (builds on book_add_trades.py). 150 staggered starts of 252 sessions, 5 accounts,
one evaluation a week, pessimistic bound.

## Grid (fixed before the run)
- Books: REF1 (flags + 10:00 + cascade + weak-day long) · B (REF1 + gap retest NQ + ES).
- Evaluation size × 1, 1.5, 2, 3 of the base (flags $130, 10:00 $600, cascade 2, weak 1, retests 2 micros).
- Funded size × 0.5, 1, 1.5 of the base.
- Plans: Lucid Pro 50K (closes at a 5th payout) · Lucid Flex 50K (5th) · Tradeify Select Flex 50K (3rd) ·
  LucidDaily 50K end-of-day (5th; funded news rule: on ~27 % of days nothing entered before 10:01, nothing on FOMC days).
## Read-out
Share of starts with a first payout within 42 sessions (2 months) and 63 (3 months), median first payout, share with no payout
in a year, 12-month net median and share of starts with net > 0. The setting is CHOSEN on starts before 2024 (highest
2-month share with a 12-month median net > 0) and READ on starts from 2024.
## What counts as "reachable"
The chosen setting pays within 42 sessions on at least 50 % of starts from 2024, with a 12-month median net > 0.
Anything less is reported as the odds, not as a plan.
