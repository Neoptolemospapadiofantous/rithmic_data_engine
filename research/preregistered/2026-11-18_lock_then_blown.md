# Gain, lock, then blown — how often, and does a smaller size after the lock help (pre-registered 2026-11-18)

Founder: "yes start step 1" (after the forward report showed both launch accounts blown once in six sessions: +$3.3k / +$2.2k
by 11-13 locked the floor at start + $100, then three losing days went through it). Program
research/programs/lock_then_blown.py → out/lock_then_blown.txt. Written BEFORE the run; never edited after (dated addenda only).

## Engine
launch_real_limits.py as it stands (abk_allfirms / abk_monthly_firms sim, MODE=path, FLAGS_CSV=flags_abkcfg_trades.csv, legs at
today's ATR, $5/contract, per-leg daily flattens as deployed = its variant 2 series). Lucid Flex 50K 3/1/3 with the generic sim's
rules; Elite Trader Funding EOD 50K 2/1/2 with sim_etf_real's rules. Periods 2010-19 / 2020-26 / 2025-26. The sims are re-written
here only to add bookkeeping and the size switch; with the switch off they must reproduce launch_real_limits.txt rows
"lucid_flex_50k 3/1/3 variant 2" and "etf_eod_50k 2/1/2 variant 3" exactly (evaluations, blow-ups, payouts) — checked in the output.

## Part A — description (no pass / fail)
1. Fresh account, first N sessions (every start day, evaluation rules, closed P&L as the forward report computes it, and the
   path version): share blown within 6 and within 20 sessions; share locked within 6; share "locked then blown" within 6 and 20.
   → how unusual the 2026-11-10 … 11-18 forward record is.
2. Whole account lives (the baseline sim): every blow-up classified by phase (evaluation / funded) and by whether the floor had
   locked in that life (peak ≥ start + 2,100); sessions from the lock to the blow-up; of all locks, the share that end in a
   blow-up before the next pass (evaluation) or payout (funded).

## Part B — ONE rule, one cut, no search
**Rule R**: on any day that starts with the floor locked AND room to the floor (balance − floor) < $1,500, the account trades the
reduced book: Lucid 3/1/3 → 2/1/2, ETF 2/1/2 → 1/1/1 (MNQ flags / weak-day / cascade; same per-leg flatten limits). Full size
otherwise. Applies in both phases.

H: R lowers blow-ups per year without lowering net $ per year.
**PASS** only if, for an account, in ALL THREE periods: blow-ups/yr are lower than the baseline AND net $/yr (payouts − fees) is
≥ the baseline. Anything else = FAIL for that account, and the launch configuration stays as it is.
Reported next to it, not part of the verdict: % months with a payout, payouts/yr, longest gap.

## Controls
- Reproduction of the two baseline rows (above).
- Placebo: the same reduced book on the same NUMBER of days per period, chosen at random among non-R days (200 draws, seed
  20261118): R must beat the placebo's median net $/yr in 2020-26, otherwise any effect is just "trade smaller sometimes".
- Scaling caveat (project memory: the today's-ATR rescale inflates dollar levels): the 2025-26 column is the least rescaled;
  report the mean scale factor per period next to the table and read 2010-19 dollar levels with that in mind.

## Not done
No other trigger levels, reduced books, or "stop for N days" variants. If R fails, no second version is tried on this history.
