# 2026-11-04 — 1-5 min flags in the 1st or 2nd hour, stop for the day once green after 1-2 flags

Founder: "what about flags and once we are green for the day after 1-2 flags we close it" → "only first 1 h" → "1st or 2nd h". Written
before the run. Read-only. Program `research/programs/flags_green_stop.py`.

Trades: `inputs_20261019/flag_wickentry_full.csv` (the NY wick-break flags, charts 1-5 min, both sides, 2010-26; exit modes `trail` and
`measured move` read separately). Points scaled to today's ATR (307 / that day's ATR, `nq_atr_edge_lab.csv`) and THEN charged the real
cost: 1.36 pts a round trip + 0.5 pt on stop exits (the ATR-scaled-cost trap avoided). One position at a time: a flag that starts before
the previous trade's exit is skipped. Windows: H1 entries 09:30-10:29, H2 10:30-11:29.

Day rules: ALL flags in the window · FIRST flag only · GREEN-STOP 2 (stop as soon as the day is green, at most 2 flags) · GREEN-STOP 3.
Size: 3 MNQ. Reads: (1) per trading day $ (mean, % green days, flags a day) by period 2011-18 / 2019-24 / 2025-26; (2) two Lucid Flex 50K
accounts on the best cell per window vs 2 × M (lottery_accounts.py model, funded = the same flag rule at 2 MNQ and, separately, the plan's
gap retest), half edge + zero edge.

Decision: worth a dry run only if a cell is positive per day in all three periods AND the 2-account result beats 2 × M on ≤3-month odds and
none-paid in both periods by more than the zero-edge control.

## Results
(appended after the run)
Run 2026-11-04 ~13:05 ET (out/flags_green_stop.txt).
**Per day:** 1st-hour flags are positive in every period; 2nd-hour flags are not (2025-26 −$8 … −$50 a day in every rule).
- H1 measured-move target: ALL +$46 / +$68 / +$44 a flag-day (3 MNQ), but green only 22-26 % of days (a few big winners).
- H1 trail: ALL +$18 / +$12 / +$43, green 45-49 %.
- **Stopping once green changes almost nothing**: GREEN2/GREEN3 lift green days by 3-6 points and give back most of the extra $ (trail
  H1: ALL +$18/+$12/+$43 vs GREEN2 +$6/+$8/+$37). Same as the 10-31 day-lock result. ~1.2-1.3 flags a day either way.
**Accounts (2 × Lucid Flex 50K, half edge):** 2 × H1 measured-move flags (GREEN3 or ALL): 2019-24 ≤3 months 2 %, none 34 %; 2025-26 none
100 %. Too few winning days to reach $3,000 before the $2,000 trail. M + H1 flags: 38 % / 18 % none (2019-24), 43 % / 24 % (2025-26) vs 2 × M
36 % / 26 % and 43 % / 19 % — the drop in none-paid is diversification (zero edge: 54 vs 58 %). **FAIL by the rule.** Trade-level only, no
timing/direction controls were run on this flag file (the 10-31 multiple-testing audit already called the flag family "likely luck").

## Amendment — "with confirmations" (founder, written before this second run)
First-hour (H1) flags only, rules FIRST and ALL, exit modes trail and measured move; a flag is taken only if its confirmation agrees
with its side, all known at the entry minute: C1 GAP the 09:30 open vs the prior RTH close is on the trade's side · C2 VIX FELL the prior
VIX close was lower than the one before · C3 VWAP SLOPE the session VWAP now vs 30 min earlier (or vs 09:31) rose for longs / fell for
shorts · C4 VWAP SIDE price at entry above VWAP for longs / below for shorts · C5 ANY2 at least 2 of C1-C4 · C6 GAP + SLOPE.
Program `research/programs/flags_confirm.py`. Same per-day read and account test (best positive-in-all-periods cells by 2019-24, 2 accounts
and M + flags); decision rule as above. 24 cells per mode → only cells positive in all three periods are reported as candidates.
Confirmations run 2026-11-04 ~13:25 ET (out/flags_confirm.txt).
Per flag-day (3 MNQ): VWAP slope / VWAP side / any-2 barely filter — a flag is a trend continuation, so ~all first-hour flags already
agree with the VWAP. GAP side and VIX FELL halve the days and raise $: measured move + VIX fell (all flags) +$56 / +$94 / +$81, green
22-29 %; trail + gap (all flags) +$15 / +$33 / +$84, green ~50 %; measured move + gap (all flags) turns negative in 2025-26 (−$26).
Accounts: every flag-only pair FAILS — 2019-24 ≤3 months 0-2 %, none 56-89 %; 2025-26 none 100 %. The cause is the account rules, not
the per-day $: measured-move flags win 20-30 % of days, so the best day is usually > 50 % of the profit (the evaluation's consistency
rule) and the run of losing days hits the $2,000 trail first; ~40 flag-days a year after a confirmation is also too few. M + confirmed
flags = 2 × M or slightly worse. **FAIL; no build.** (No timing/direction controls were run; selection of 3 cells out of 28.)
Follow-up (founder: "so with trail they are profitable"), same model, inline run 2026-11-04 ~13:40 ET: trailing-stop first-hour flags on
accounts — all flags / + gap / + VIX fell, 3 and 6 MNQ. 2 × trail-flag accounts: 2019-24 ≤3 months 0-4 %, none 51-94 %; 2025-26 none
76-100 %. At 3 MNQ the trail flags make ≈ $1,000 a year (76 flag-days × ~$14) — the $3,000 target is ~3 years away; at 6 MNQ the losing
streaks hit the $2,000 trail. M + trail flags ≈ 2 × M or worse. Profitable per trade, too thin per account: FAIL.

## Amendment 2 — "each day we take a winning trade and stop in green" (founder; written before this run)
Window 09:30-10:59 entries, all NY 1-5m flags, exits trail and measured move, one position at a time. Rules: ALL · FIRST · GREEN-UNTIL
(keep taking flags until the day's P&L is above 0, then stop; no count limit) · GREEN-UNTIL with a day loss stop of $300 / $600 at 3 MNQ.
Reads: per flag-day mean $, % green days, t, years positive, worst day; then 2 Lucid Flex accounts (eval 3 MNQ; funded same rule 2 MNQ and
the plan's gap retest) vs 2 × M, half edge + zero edge. Program `research/programs/flags_green_until.py`.
Amendment 2 run 2026-11-04 ~14:00 ET (out/flags_green_until.txt).
Per flag-day (3 MNQ, 09:30-11:00): stopping once green lifts green days only where trades are short — trail 45 → 54 % (but $ +17.6 →
+12.4, t 2.24 → 1.94); measured move 27 % → 27 % ($ +54.8 → +53.9, t 4.24 → 4.33) because most measured-move days never turn green before
11:00. A $300 day stop caps the worst day (−$1,102 → −$625) at ~no cost. "Take a winning trade each day" is not reachable: at best 54 %
of days end green.
Accounts (half edge): 2 flag-only accounts still fail (2019-24 ≤3 months 1-6 %; 2025-26 none 62-100 %). **M + measured-move green-until**:
2019-24 ≤3 months 36 % (= 2 × M), none 26 → 5 %, median +$621 → +$1,050 (zero edge: none 58 → 54 % — the gain beats the control);
2025-26 ≤3 months 43 % (=), none 19 → 24 %, median +$722 → +$180. Better in 2019-24, worse in 2025-26 (21 starts): not a replacement;
a candidate for the second account ONLY if the flag rule passes edge_lab controls first.

## Bot parity + a research bias (2026-11-04 ~13:30 ET; founder: "we will run the flags" → Both)
Trend mode `wick_flag` replayed over 2010-26 1m bars one chart at a time (research/programs/wick_flag_parity.cpp → out/wick_flag_parity.txt,
trade list out/wick_flag_engine_trades.csv): 96-99 % of the research's 09:45-11:00 trades reproduced at the same entry price (1m 1,436 / 1,452 …
5m 337 / 350). The engine has 238 extra 1m trades (66 2m, 21 3m, …): the generator skips a flag whose trigger and stop trade in the same
minute (stop assumed first) — those are immediate losers (−4.8 to −12 raw pts). Re-computed per flag-day at 3 MNQ with the engine's trades:
all 1-5m +$33.2 (t 2.67, 2025-26 +$7.5) vs +$52.8 (t 4.13) on the research list; stop once green + −$300 +$35.3 (t 2.99, 2025-26 +$27.7);
2-5m only +$53.8 but 2025-26 −$26.4; 1m alone +$12.6 (t 1.16). The account sims above used the research list → optimistic for 1m.
