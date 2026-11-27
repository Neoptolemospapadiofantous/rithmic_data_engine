# Corrected launch sim (pre-registered 2026-11-10, before any run)

Why: the independent rebuild (research/programs/independent_account_sim.py → out/independent_account_sim.txt) showed the launch
numbers (abk_allfirms / launch_real_limits / leg_conflict_guard: combo 62-72 % of months, +$21-22k/yr) are inflated by the
"today's ATR" rescaling (ANOW 680 was a one-day snapshot lifted by the 2026-03-20 → 09-18 data hole) and rest on rule readings that
were never checked against Lucid's own pages. Program: research/programs/abk_corrected_launch.py → out/launch_corrected.txt.
abk_monthly.py / abk_monthly_firms.py / abk_allfirms.py / launch_real_limits.py are NOT modified (old outputs stay reproducible).
This file is not edited after the first run; dated addenda only.

## Corrections
1. **Bars**: the filled caches /media/theone/381C48C51C48803C/databento_20261110/cache_filled/NQ.csv (hole filled, hole_recheck.py);
   flags = the filled replay of config/abk_flags_config.json (cache_filled/work/out_filled/flags_abkcfg_trades.csv, copied to
   out/flags_abkcfg_trades_filled.csv). Weak-day and cascade legs: the abk_monthly.py generators, unchanged, on the filled bars.
2. **ANOW** = median of the last 20 sessions' ATR14 (Wilder, RTH bars) on the filled bars; no true range is taken across a gap of
   more than 10 calendar days. Printed.
3. **Three dollar frames**, side by side: **U** unscaled real historical dollars; **S** gross points × ANOW / ATR(day), cost unscaled
   (the old frame, corrected ANOW); **S2** the same with the COST scaled by the same factor (the "ATR-scaled cost" trap: an unscaled
   cost against scaled-up early-year P&L hides the cost).
4. **Cost per MNQ contract per trade**: $2.50 (measured: commission 1.82 + ~1 tick) = HEADLINE; $5.00 (the old engine's setting) = stress.
5. **Lucid Flex 50K, official pages read 2026-11-10** (support.lucidtrading.com 12945815 drawdown; intercom 12945796 payouts):
   EOD trailing MLL $2,000 that locks at $50,100 once the closing balance has exceeded $52,100, in the evaluation AND funded (the
   lock stays; the independent sim's no-lock evaluation is not supported by the page); breach = balance incl. the day's worst open
   loss (minute path, all legs) ≤ MLL; evaluation: +$3,000, ≥ 2 days, best day ≤ 50 % of profit, fee $80.50, restart next session;
   funded payout: 5 days ≥ $150 in the cycle AND positive net profit for the cycle; amount = min($2,000, 50 % of profit above
   $50,000), minimum $500, 90 % to the trader; **after a payout the MLL sits at $50,100** (new vs the old engine, which left the
   floor where it was); **maximum 5 payouts per account, then the account is moved live** → modelled as the funded account ending
   after its 5th payout and a new evaluation starting the next session (the live account's income is NOT modelled — understates);
   the variant "continues unchanged after 5" is reported to show the effect.
   **Payout policy** (a trader's choice, not a firm rule; fixed now): HEADLINE = "buffer": request a payout only when the balance
   AFTER the payout is ≥ $52,100 (a full $2,000 above the locked MLL — the sane way to run an account whose floor jumps to $50,100 on
   the first request). Also reported: "first" = request on the first eligible day (the old sims' policy).
6. **ETF EOD 50K**: sim_etf_real of launch_real_limits.py, unchanged (fees $347 + $87 per pass), same frames and costs.
7. Per-year rates on CALENDAR years (period's first to last session date / 365.25); months = every calendar month in that span.
   Short sessions (< 350 RTH bars) are KEPT for the flags leg (their flag trades count; no weak-day / cascade trade is generated on
   them and they do not update ATR — the generators need a full session).
8. Legs independent and netted (R0 of 2026-11-10_leg_conflict_guard.md): no per-leg or account-wide flatten in the main rows. One
   reference row with the deployed per-leg flattens (flags −1300 / −850, weak −1500, cascade −1200 / −800) in the headline frame.

## Runs
A. **Reconciliation**: flags-only 3 MNQ on Lucid under the independent sim's settings (UNFILLED cache and list, frame U, $0.50,
   evaluation without the lock, no positive-cycle rule, MLL unchanged after a payout, no 5-payout cap, policy "first", its periods
   2010-07..2019-12 / 2020-01..2026-11 / 2025-01..2026-11) → must give its evaluations / passes / payouts (1/1/13, 7/5/16, 3/2/2) or
   the difference is explained. Then the official rules on the same book.
B. Flags-only 3 MNQ Lucid; Lucid 3/1/3; ETF 2/1/2; combo (both accounts; a month is paid if either pays) — periods 2010-19 /
   2020-26 / 2025-26 on the filled bars; frames U / S / S2 × cost $2.50 / $5.00. Metrics: % months paid, payouts/yr, evaluations/yr,
   blowups/yr (failed evaluations + funded breaches), net $/yr (payouts to the trader − fees), longest gap in months, and the median
   sessions to the first payout from a fresh start (starts every 5 sessions with ≥ 252 sessions left, 252-session horizon; share of
   starts with no payout in it) for 2020-26 and 2025-26.
C. **Size sweep, description only (NOT a selection)**: Lucid, frame U, $2.50, 2020-26 and 2025-26, flags/weak/cascade
   3/1/3, 5/2/5, 8/3/8, 10/2/1 MNQ.

## PASS — "the plan still holds" (fixed now)
Headline = frame S2, corrected ANOW, $2.50, official Lucid rules with the 5-payout cap, policy "buffer", ETF real rules, R0:
combo ≥ 50 % of months paid AND net > 0 in 2010-19, 2020-26 and 2025-26; AND in frame U for 2025-26 the combo net > 0.
Otherwise the plan's expectations are restated to the headline-frame numbers (and the U-frame numbers for 2025-26) in the report.
