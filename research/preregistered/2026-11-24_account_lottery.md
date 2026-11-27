# Each prop account as a lottery ticket — does more size per account pay? (pre-registered 2026-11-24, before any run)

Founder: "at 1NQ its 118k" → "if I treat each account as a lottery". Idea: buy cheap evaluations, trade them big, accept that most
blow, live off the few that pay. Earlier reads (ledger): bigger size bought no speed past ~$150 / day (row "FASTEST FIRST PAYOUT"),
5 / 2 / 5 lost to 3 / 1 / 3 (2026-11-10). Not run before: a size ladder up to 1 NQ per leg, read per TICKET (per evaluation bought).

Books, sizes in MNQ (flags / 10:00 momentum / cascade), legs and Lucid Flex 50K sim exactly as 2026-11-24_survivors_book.md:
FLAGS only 1, 3, 5, 10 · PAGE3 3/1/3, 6/2/6, 10/3/10, 10/10/10 (1 NQ on every leg) · CURRENT 3/1/3 (flags / weak-day / cascade) as the reference.
Per book and period (2020-26, 2024-26), frames S and U, one continuous path: tickets (evaluations) bought per year, cash paid out per
ticket, net per ticket after the $80.50 fee, net per year, payouts per year. Frame S 2020-26: 300 block-bootstrap resamples (20-session
blocks, same days for all books) → net per ticket and net per year, 5 / 50 / 95 %.
Read: the LOTTERY works if a bigger size has a higher net per ticket than 3/1/3 with the bootstrap 5th percentile of the difference in
net per YEAR above 0. Otherwise it does not. Description of expected value; a positive read is not a plan (no account limit, fee
changes, or the firm's activity rules are modelled).
Program research/programs/account_lottery.py → out/account_lottery.txt. One run.

## Result 2026-11-24 (after the run; rules unchanged) — out/account_lottery.txt
**The lottery does NOT work.** More size buys more tickets, not more money: the net per year stays ≈ $2-4k up to about 5 MNQ of
flags or 3 / 1 / 3 and FALLS beyond it.
Frame S, 2020-26, one path — tickets a year / net per ticket / net per year:
FLAGS 1: 0.3 / +$8,087 / +$2,364 · FLAGS 3: 2.2 / +$1,713 / +$3,755 · FLAGS 5: 3.8 / +$915 / +$3,476 · FLAGS 10 (1 NQ): 8.8 / +$353 / +$3,092
PAGE3 3/1/3: 10.7 / +$253 / +$2,701 · 6/2/6: 17.5 / +$151 / +$2,646 · 10/3/10: 24.0 / +$43 / +$1,031 · 10/10/10 (1 NQ each): 24.8 / +$69 / +$1,704
Bootstrap (median net per ticket / net per year): 3/1/3 +$461 / +$4,268 · 6/2/6 +$136 / +$2,454 · 10/3/10 +$30 / +$798 ·
10/10/10 +$24 / +$652 (5th percentile −$2.3k a year). 1 NQ of flags: +$226 / +$1,870 (5 %: −$805).
Why: the payout side is capped ($2,000 a payout, 5 payouts, 50 % of profit), the loss side is not shortened by size — a 1-NQ day swings
$3.5-3.8k (sd) against a $2,000 trailing limit, so the account dies before the winners arrive, and the 40 % consistency rule in the
evaluation stops one big day from passing it. The ticket price is small ($80.50) but each ticket's expected cash falls faster than size rises.
The best per-ticket value is the SMALL size (flags 1 MNQ: +$8k per ticket, one ticket every 3 years) — the opposite of a lottery.
