# 2026-11-03 — more from the payouts: account count, withdrawal size, funded size ladder on Lucid Flex 50K × the multi book

Written BEFORE the run. Founder: "we need more so we can improve the performance … of the payouts". The account and book are the
recommended ones (overnight §21-27): Lucid Flex 50K, multi book M (eval pair 4/cascade 4/weak-day 4 at 3 MNQ-equivalent sizing is the
3/2 cell: eval 3, funded gap retest 0.75R at 2), same trade files, volatility sizing and Flex rules as research/programs/head_to_head.py
(the 2026-11-03 h2h/pro_vs_flex runs). Lucid rules found online today (third-party, to confirm with support): up to **5 funded / 10 total
accounts per household**, copy trading across one's own accounts allowed. Program `research/programs/payout_levers_flex.py`.

## Levers (each alone, then the best combination; nothing else changes)
1. **Accounts in parallel, N ∈ {1, 2, 3, 5}**, copying the same trades. Start: (a) all on the same day, (b) staggered one week apart.
   Budget per account slot $361 (4 attempts at $90.30). Measured over 12 months (2025-26 starts: 6 months — AMENDED after the first run crashed: too few complete 12-month windows after 2025 starts; that crashed run had shown the N=1-2 rows on a single 2025 window): money paid (all accounts), fees,
   P(≥ 1 payout within 3 months), worst cumulative cash position (fees − payouts), months with ≥ 1 payout.
2. **Withdrawal size**: take {25 %, 50 % (Flex max)} of profit at each eligible payout (cap $2,000).
3. **Funded size ladder**: 2 MNQ fixed (base) vs 2 → 3 once the funded balance is ≥ $1,000 above start vs 2 → 3 after the first payout.
4. **Eval size**: 3 (base) vs 4 — only as a check, the 9-cell grid already chose 3.
Edge kept 100 % and 50 % (per-year centring, as in honest_plan_odds). Periods 2019-24 and 2025-26, a start every 5th session.

## Bar (fixed now)
A lever is ADOPTED only if, at edge kept 50 %, in BOTH periods it raises EV (paid − fees per start, per account) AND does not raise
the never-paid share by more than 3 points; for N accounts the metric is money per month and worst cash position, and a choice of N
is a budget question for the founder (reported, not adopted). The combination is reported for the founder.

## Results (appended after the run)
Run 2026-11-03 ~07:40 ET. Output `research/programs/out/payout_levers_flex.txt`. Sim check: the base cell reproduces pro_vs_flex's Flex 3/2
(≤3 mo 47 % / never 10 % / EV +$1,375 vs 47 / 9 / +1,439).

**Single-account levers — NONE adopted; the base (take the 50 % max, funded 2 fixed, eval 3) stays.** At edge kept 50 % (≤3 mo / never / EV):
| lever | 2019-24 | 2025-26 |
|---|---|---|
| base | 40 / 16 / +703 | 47 / 24 / +415 |
| take 25 % | 11 / 42 / +512 | 24 / 74 / +65 — 25 % of profit is often < the $500 minimum, so payouts don't happen |
| ladder 2→3 at +$1,000 | 37 / 21 / +608 | 47 / 24 / +494 |
| ladder 2→3 after 1st payout | 40 / 16 / +640 | 47 / 24 / +534 (better in 2025-26 only → fails "both periods") |
| eval 4 | 39 / 29 / +452 | 41 / 18 / +536 |
| funded 3 fixed | 42 / 37 / +506 | 56 / 44 / +638 |

**Accounts in parallel — the one lever that multiplies the money** (Lucid: up to 5 funded per household, copying own accounts allowed).
At edge kept 50 %, 2019-24, 12 months, $361 budget per account:
| accounts | net $ mean / median | fees | months with a payout | paid ≤ 3 mo | worst cash (mean / 10th pct) | portfolios losing money |
|---|---|---|---|---|---|---|
| 1 | +703 / +612 | 361 | 1.6 | 40 % | −239 / −361 | 16 % |
| 3 same day | +2,109 / +1,835 | 1,084 | 1.6 | 40 % | −716 / −1,084 | 16 % |
| 3 a week apart | +2,127 / +1,627 | 1,084 | 2.2 | 46 % | −692 / −1,084 | 16 % |
| 5 same day | +3,516 / +3,059 | 1,806 | 1.6 | 40 % | −1,193 / −1,806 | 16 % |
| 5 a week apart | +3,561 / +2,558 | 1,805 | 2.6 | 50 % | −1,123 / −1,625 | 12 % |
2025-26 (6-month portfolios) the same shape: 5 a week apart +$1,990 mean, paid ≤ 3 mo 50 %, 19 % losing.
What it says: the money scales almost linearly with the number of accounts (same edge, N× size), and so does the cash at risk. Same-day
copies are one bet N times (all win or all lose together). **Staggering the starts a week apart** costs nothing in expected money and
raises the chance of a payout within 3 months (40 → 50 % at 5 accounts), the months with a payout (1.6 → 2.6 a year) and lowers the share
of losing portfolios (16 → 12 %). Choice of N is the founder's budget call: 5 accounts ≈ $1,800 of fees over a year for ≈ +$3,500 expected
at half the measured edge (+$6,900 at the full edge), with a 1-in-10 worst cash dip of about −$1,600.

## CORRECTION (2026-11-03 ~08:40 ET) — daily-loss-limit bug in the Python account sims
Found by the goal/payout audit agent, verified: `if dip <= -dll: p = max(p, -dll)` keeps a trade's later recovery after its open loss passed
the DLL; the executor (and C++ payout_sim.hpp:147-150, "close at the limit") flattens at −DLL. Correct line: `p = -dll`. The same line is in
head_to_head.py, flex_size_tiers.py, growth25_official.py, plan_tests_20261103.py (→ honest_plan_odds) and ~10 older sims. It mostly hits
the weak-day long (no stop). Re-run of THIS test (out/payout_levers_flex_dllfix.txt; no-DLL variant out/payout_levers_flex_nodll.txt), base
cell at edge kept 50 %, 2019-24 → 2025-26:
| | as reported | corrected (flatten at −$1,200) |
|---|---|---|
| 1 account ≤3 mo / never / EV | 40 / 16 / +703 → 47 / 24 / +415 | **35 / 34 / +461 → 47 / 24 / +405** |
| 5 accounts a week apart: mean / median / losing | +3,561 / +2,558 / 12 % | **+2,367 / +831 / 35 %** (2025-26 +1,925 / +768 / 19 %) |
Conclusions that still hold: accounts in parallel multiply the money; staggering helps; the single-account levers do not help. What changes:
in 2019-24 one budget in three never pays, and five staggered accounts lose money about a third of the time at half edge. The program file
in research/programs/ is NOT yet patched (pending a decision to fix all sims together).
