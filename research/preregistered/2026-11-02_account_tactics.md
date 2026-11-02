# 2026-11-02 — Account tactics for the founder's 25K (pre-registration)

Goal (founder: get a 25K prop account PAID as fast as possible with the setups we already have). Lane: ACCOUNT
TACTICS only — no new setups, no new parameters on a setup. Written BEFORE any policy below is run.

## Account rules (fixed)
Eval $59 ($60 reset, every attempt counted at $60), target +$1,500 at end of day, $1,000 END-OF-DAY trailing drawdown
(an intraday touch of the floor fails; the floor stops trailing at start + $100), $600 daily loss limit, max 10 MNQ,
no eval consistency rule. Funded: payout check every 5 trading days; best day ≤ 35 % of the cycle's profit; payout =
min($1,000, 50 % of profit); same $1,000 EOD trail and $600 DLL; max 5 accounts. DLL default = ends the day (flatten at
−$600); secondary report = touching the DLL fails the account.

## Trades (fixed, not tuned here)
The engine's own replay of `config/prop25k_multi_config.json` (trend mode multi: the 10:00 pair `path_dir` 1R,
cascade `opening_drive` 3R, weak-day long `hold`; one position at a time), scratch `e2e` over the edge_lab NQ cache
2011-01 → 2026-10, eval phase and funded phase (pair alone); single-setup files from the same binary with the other
eval quantities set to 0 (scratch config copies). Points scaled to today's ATR 307, − 3.5 pts round-trip cost; MAE
at today's size. $2/pt/MNQ. Account sim = scratch passers.py `run()` (DLL tested before the floor), each start
followed 12 months (252 sessions), rebuy on every failure, eval → funded the next session.

## Split (fixed)
TUNE = starts 2011-01 → 2018-12 (12-month windows end in 2019; also the DP's trade distribution and every frozen
constant — median win W_k and median loss L_k per setup — use 2011-19 trades only). TEST = starts 2020-01 → 2025-10.
The winner of each family is chosen on TUNE by median first payout (ties: % paid ≤ 3 months, then net/yr) and frozen;
TEST is reported for every policy, but only the frozen picks count as results.

## Policies (37)
Eval sizing (eval book = all three setups; funded = pair 2 unless stated):
- E00 plan: 4/4/4 flat (reference). Also reported: funded pair 1 (the dry-run change), not a tactic.
- E01 finish: flat 4; when the gap to +$1,500 is reachable by one median win at ≤ 10 MNQ, size = max(4, ⌈gap / (2·W_k)⌉).
- E02 finish + floor guard: E01, but never a size whose (stop or L_k) loss would touch the floor.
- E03 / E04 / E05 room sizing: u = clamp(⌊f·(balance − floor) / (2·L_k)⌋, 1, 10), f = 0.33 / 0.5 / 0.75.
- E06 / E07 room sizing f = 0.5 / 0.75 + the E01 finish rule.
- E08 shrink near the floor: 4, but 2 when balance − floor < $500.
- E09 grow when the floor is far: 6 while balance − floor ≥ $900, else 4.
- E10 / E11 / E12 DP: value iteration over (balance, peak) on a $25 grid with the 2011-19 per-setup empirical
  (net, MAE) distribution, setup mix = 2011-19 frequencies, each trade treated as its own day; u ∈ 1..10 maximising
  P(reach +$1,500 before the floor) with discount per trade γ = 1.00 / 0.97 / 0.93.
Day rules (on the plan 4/4/4):
- D01 stop for the day after the first winner. D02 / D03 stop after day P&L ≥ +$300 / +$600. D04 stop after the first loser.
- D05 skip a trade whose stop at its size (stop distance known at entry; the hold uses L_k) would exceed the DLL left today.
- D06 as D05 but shrink to the largest size that fits (skip if 1 does not). D07 shrink so the stop cannot touch the floor.
Funded (eval = plan 4/4/4):
- F00 pair 2 (plan). F01 pair 1. F02 pair 1 until the first payout, then pair 2. F03 pair 2 + cascade 1. F04 pair 1 +
  cascade 1. F05 all three at 1. F06 all three at 1 until the first payout, then pair 2. F07 pair room sizing f = 0.5.
  F08 pair 1 until the first payout, then pair 2 + cascade 1. F09 pair 2 until the first payout, then pair 1.
Accounts (each account = its own eval → funded chain, rebuy on failure; first payout = the earliest of the accounts;
evals and money summed; funded = pair 2 on every account):
- A01 plan + a second account pair-only eval 4. A02 pair-only 4 | cascade + weak 4/4 (disjoint setups). A03 plan 4/4/4 |
  plan 2/2/2. A04 plan | plan started 10 sessions later. A05 three accounts pair 4 | cascade 4 | weak 4. A06 plan | cascade + weak 4/4.
Combined (1): the frozen TUNE winners of E and D (each only if it beat E00 on TUNE) + the frozen F winner.

Total: 37 policies (E 13, D 7, F 10, A 6, combined 1). Expect the best of each family to be flattered on TUNE.
Report per policy: median first payout, % paid ≤ 1 / 2 / 3 months (21 / 42 / 63 sessions), eval blow-up per attempt,
evals/yr, net/yr after fees — TUNE and TEST, DLL-ends-day; the frozen picks also with DLL-touch-fails.

## Results (appended after the run; scratch tactics/runall.out, frozen.out)
Plan E00: TUNE median 2.5 mo, ≤3 mo 57 %, blow-up 66 %, $2,010/yr; TEST 2.1 mo, 64 %, 61 %, $2,408/yr.
Frozen TUNE picks → TEST: E06 (room 0.5 + finish) 2.3 → 2.2 mo, ≤3 mo 63 %, blow 59 %, $2,353 (no better than the plan);
D: none beat the plan on TUNE (97 % of eval days carry one trade, so day rules are inert; D05 skips every trade at 4 MNQ
because one stop ≥ $600); F00 (pair 2) = the plan (every other funded variant is slower or pays less); A04 (plan + a
second plan account 10 sessions later) 2.3 → 2.0 mo, ≤2 mo 50 %, ≤3 mo 66 %, $4,677/yr for two accounts (≈ the plan per
account). Combined = E06 + F00 = E06. DLL-touch-fails: plan 2.2 mo / blow 75 %; E06 2.3; A04 2.0. DP sizing (E10-12) lowers
eval blow-up 61 → 57-58 % on TEST at equal speed and money but is not faster. VERDICT: no account tactic beats 2.1 months.
