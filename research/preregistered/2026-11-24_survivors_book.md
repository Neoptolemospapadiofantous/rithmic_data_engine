# Survivors book vs the current prop book (pre-registered 2026-11-24, before any run)

Founder: "run the survivors book comparison" + "current winning runable strategies".
The dry prop books run flags + weak-day long + cascade (Lucid Flex 50K 3 / 1 / 3 MNQ). The 2026-11-12 false-discovery audit keeps the
10:00 momentum trade, gap retest, ES gap retest and gap breakout and puts weak-day and the cascades on WATCH. Every survivor has a
running dry executor (m10so_*, leg_gap_or_retest, leg_es_gap_or_retest, leg_gap_breakout, abk_flags). Question: is a book of the
survivors better on a prop account than the book now in forward test?

## Books (flags 3 MNQ in all of them)
- CURRENT  = flags 3 + weak-day 1 + cascade 3 MNQ (the Lucid dry book), legs from abk_corrected_launch.build, unchanged.
- S3       = flags 3 + 10:00 momentum m + gap retest m MNQ.
- S5       = flags 3 + 10:00 momentum m + gap retest m + gap breakout m MNQ + ES gap retest m MES.
m = the whole number 1…6 whose book has the daily closed-P&L standard deviation (frame S, all sessions, $2.50 cost) closest to
CURRENT's — equal risk, fixed by this rule before any account result is seen. m − 1 and m + 1 are printed as a sensitivity read only.

## Legs
- Flags: out/flags_abkcfg_trades_filled.csv (as the launch sims).
- 10:00 momentum, the scale-out the page and the m10so dry units trade: signal at the 09:59 close (straightness of the last 45
  minutes ≥ 0.30, price on the move's side of the 09:30 VWAP and of the open), entry 10:00 open, 1 R = 0.15 × ATR14 (mean of 14 prior
  RTH ranges), half off at +1 R, the other half's stop to entry, flat 15:54. Rebuilt from the hole-filled bars (volume_pattern_working.m10).
- Gap retest, gap breakout, ES gap retest: edge_lab walk-forward trades on the hole-filled cache
  (edge_lab_filled/out_filled/reports/<id>__full.wf_trades.csv), gross points; entry price = open of the entry bar (checked: reproduces
  the lists' adverse excursion, median error 0). $2 per point per MNQ, $5 per MES.
Open P&L per minute for every leg (each open trade at its bar's adverse extreme, never beyond its stop), summed across legs; a day's
worst = the lowest summed value, as in the launch sims. Cost $2.50 per micro per trade. No per-leg or account-wide daily stop on either side.

## Account and method (as research/programs/account_distributions.py)
Lucid Flex 50K, default product (40 % consistency / 3 days, $80.50), live account after the 5th payout (LV1); sim_lu copied unchanged.
Frame S (points scaled to the 20-session median ATR, cost unscaled) is the headline, frame U (real dollars) the cross-check.
1. Fresh starts every 5 sessions, 252-session horizon, periods 2010-19 | 2020-26 | 2024-26: net $ distribution, P(net > 0),
   share with no payout, median sessions to the first payout, evaluations bought.
2. Steady state on the single path per period: net $ / year, payouts, evaluations, blown accounts per year.
3. Paired block bootstrap, 2020-26, frame S: 300 resamples of 20-session blocks, the SAME days for both books, difference in net $ / year.
4. Own account, frame U: net $ / year, deepest drawdown (intraday worst included), worst day.

## Verdict rule (S3 is the primary book; S5 is judged the same way, as a secondary read)
BETTER than CURRENT if, in frame S at 252 sessions, in BOTH 2020-26 and 2024-26: P(net > 0) is at least 5 points higher AND the median
net is higher, AND the bootstrap's 5th percentile of (survivors − current) is above 0. WORSE if all three hold the other way.
Otherwise NO DETECTABLE DIFFERENCE. Known in advance: the same comparison between similar books has so far always ended in "no
detectable difference" (2026-11-10), and both books share the flags leg.

Program research/programs/survivors_book.py → out/survivors_book.txt. One run (SMOKE=1 prints leg counts, the check against
book() and the chosen m only). No rule changes after the run.

## Result 2026-11-24 (after the run; rules unchanged) — out/survivors_book.txt
**NO DETECTABLE DIFFERENCE, both survivors books.** The engine check is exact (CURRENT rebuilt here = abk_corrected_launch.book() to
$0.000000 in both frames). Equal-risk sizes by the rule: S3 m = 4 (daily sd $1,158 vs CURRENT $1,081), S5 m = 2 ($1,200).
Lucid Flex 50K, fresh starts, frame S, 252 sessions — P(net > 0) / median net / no payout / median sessions to the first payout:
- 2010-19: CURRENT 50 % / +$110 / 50 % / 252 · S3 47 % / −$483 / 53 % / > 252 · S5 41 % / −$644 / 59 % / > 252
- 2020-26: CURRENT 60 % / +$1,076 / 40 % / 212 · S3 65 % / +$2,835 / 35 % / 163 · S5 56 % / +$592 / 44 % / 225
- 2024-26: CURRENT 100 % / +$6,395 / 0 % / 129 · S3 34 % / −$1,046 / 66 % / > 252 · S5 47 % / −$805 / 53 % / > 252
S3 is a little better over 2020-26 and much worse over 2024-26; the 2024-26 read is 95 overlapping starts inside one ~3-year path.
The sensitivity rows show how little these reads carry: S3 at m = 3 → 33 % and at m = 5 → 63 % in 2024-26 (m = 4: 34 %).
Bootstrap 2020-26 (net $ / yr): CURRENT +$4,213 (5-95 %: +1,030 … +7,835), S3 +$5,849, S5 +$4,308; S3 − CURRENT +$1,597
(−2,731 … +6,079), better in 74 % of resamples; S5 − CURRENT +$292 (−4,060 … +4,215).
Steady state: S3 buys more evaluations and blows more accounts (13.4 vs 9.1 a year in 2020-26) for about the same net.
Own account, real dollars: 2020-26 CURRENT +$18.5k / yr, drawdown $8.5k, 29 % losing months · S3 +$25.1k, $11.7k, 20 % · S5 +$24.1k,
$9.4k, 20 %. 2024-26: CURRENT +$26.5k / $8.1k / 26 % · S3 +$25.4k / $11.7k / 20 % · S5 +$22.6k / $9.0k / 23 %.
Reading: swapping the watch legs for the audit's survivors does not change the prop outcome — every book is carried by the same flags
leg and capped by the same $2,000 trailing drawdown. No reason to change the books in forward test. On own capital the survivors books
earn about a third more over 2020-26 with fewer losing months and a deeper drawdown; about equal since 2024.
