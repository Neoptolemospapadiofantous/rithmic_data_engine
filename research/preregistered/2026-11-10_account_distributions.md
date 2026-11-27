# Account-level decisions on DISTRIBUTIONS (pre-registered 2026-11-10, before any run)

Why: the batch-2 audit showed every single-path account number (launch_real_limits, leg_conflict_guard, launch_cost_sizing,
abk_corrected_launch) is driven by one long-lived account per period, and that variant comparisons swing 20-50 pp on noise.
Program: research/programs/account_distributions.py → out/account_distributions.txt. Builds on abk_corrected_launch.py (its
functions are exec'd, not modified). This file is not edited after the first run; dated addenda only.

## 0. Lucid rules, from Lucid's own help centre (read 2026-11-10, before the run)
- Evaluation (support.lucidtrading.com/en/articles/12945790-lucidflex-evaluation-account): 50K target $3,000, MLL $2,000,
  consistency "40% (50% with add-on)"; "Pass in as few as 3 days with 40% consistency, or 2 days with the 50% consistency add-on";
  "Customize at checkout: Daily Loss Limit On or Off, and 40% or 50% consistency"; one-time fee. Limits 4 minis / 40 micros.
- Consistency (…/12945805-lucidflex-consistency-percentage): "Largest Single Day Profit / Account Profit"; evaluation only.
- Customization (…/16226050-lucidflex-customization): 40 % = "Lowest price", 50 % "Added at checkout for a small fee"; DLL Off =
  "higher evaluation purchase price". **No price is printed on the help centre.** Prices used: $80.50 (default 40 % / 3 days) and
  $90.30 (50 % / 2-day add-on) from docs/payout_plan_2026-11-02.md — both are DLL-ON prices with a discount code; the sim has NO
  daily loss limit, so the true DLL-off fee is higher and unknown → a fee-stress row at $150 per evaluation is reported.
- Funded (…/12945795, …/12945808 scaling plan): no consistency; scaling 20 micros at $0-999 profit (our 9 MNQ max fits).
- Drawdown (…/12945815): EOD; MLL locks at start + $100 once the balance exceeds $52,100; after a payout request the MLL sits at
  the locked balance. Payouts (…/12945796): 5 days ≥ $150, positive net cycle, 50 % of profit up to $2,000, min $500, 90/10,
  up to 5 payouts then live.
- Live (…/16558826-new-live-structure): after payout 5 the trader enters the live review pool; "All simulated prop accounts are
  closed when a trader is moved live"; live account starts at $0 balance with a $2,000 starting drawdown (50K), EOD, MLL locks at
  +$100 once live profit equals the drawdown; daily payouts; Live Bonus $2,000 (90/10) after a $4,000 live profit target and 20
  trading days; a trader "may return to purchase a new evaluation after blowing a live account", cooldown 2 weeks.
  The split on ordinary live payouts is not stated. Commission (…/11508978): MNQ $0.50 per side.
**Model.** HEADLINE product = the DEFAULT evaluation (40 % consistency, ≥ 3 days, $80.50); VARIANT = add-on (50 %, ≥ 2 days, $90.30).
After the 5th funded payout the sim account ends and a LIVE account starts: balance 0, floor −2,000 trailing the EOD peak and
locking at +100 once the peak ≥ 2,000; breach on the minute-path worst; payout policy: whenever balance ≥ 2,600, withdraw down
to 2,100 (min $500), 90 % to the trader (ASSUMED split); one Live Bonus of $1,800 net when cumulative live profit ≥ 4,000 and
≥ 20 live sessions (counted once per live account); when the live account breaches: 10-session cooldown, then a new evaluation.
HEADLINE = this live model ("LV1"); bound "LV0" = identical timeline with ZERO live income; reference "LVC" = the corrected-launch
treatment (new evaluation the next session, not allowed by the page). ETF EOD 50K: real rules as in abk_corrected_launch.sim_etf.
Funded-phase payout policy "buffer" (as pre-registered in 2026-11-10_launch_corrected.md), unchanged.

## Data, frames, costs
Filled caches (cache_filled/NQ.csv), flags = out/flags_abkcfg_trades_filled.csv, weak-day and cascade generators of
abk_corrected_launch.build (unchanged). ANOW = its 20-session median. Frame **S** (points × ANOW/ATR(day), cost unscaled) =
HEADLINE; frame **U** (real dollars). Cost $2.50 per MNQ per trade = headline, $5 = stress. Trade-level rebuild (per-trade
minute paths) must reproduce abk_corrected_launch.book() for R0 to the cent — check line printed.

## 1. Fresh starts
A new trader every 5 sessions; periods 2010-19, 2020-26, recent = 2024-01-01 → 2026-11; horizons 126 and 252 sessions.
Lucid 3/1/3 alone, ETF 2/1/2 alone, both. Per cell: net $ quantiles 5/25/50/75/95, P(net > 0), % months paid (median, mean; months =
calendar months in the window), P(no payout), evaluations bought (mean), sessions to the first payout (median, never = censored
at the horizon). Frames S and U, costs $2.50 and $5.

## 2. Steady state
Block bootstrap of the DAILY rows (closed $, worst-open $, all legs of the day together): blocks of 20 consecutive sessions
drawn with replacement inside the period, 500 paths of 1,260 sessions per period (seed 20261110), months = 21-session buckets.
Distribution (5 / 50 / 95 %) of % months paid and net $/yr. Frame S, $2.50, headline rules; LV0 and add-on variants shown.

## 3. Decisions (paired)
Baseline = Lucid 3/1/3, R0 (independent legs netted), no flatten, +0 ticks, headline rules, frame S, $2.50. Each variant is run on
the SAME fresh starts (252-session horizon) and the SAME bootstrap paths.
(a) R4 one position at a time across legs (first entry wins; tie order weak-day, flags, cascade).
(b) account-wide daily flatten at −800 / −1,000 / −1,500 (flatten at the first minute the combined path ≤ −G, value of that
    minute, no later entries); the deployed per-leg flattens (Lucid −1300 / −1500 / −1200; ETF −850 / −1500 / −800).
(c) sizes 1/1/1, 2/1/2, 5/2/5, flags-only 3, flags-only 5.
(d) +2 ticks ($1.00 per MNQ) on every entry and on every stop exit (flags: reason stop; cascade: stop; weak-day: entry only),
    charged in unscaled dollars.
(e) Lucid alone vs Lucid + ETF (the difference = ETF's own net on the same starts).
(a), (b), (d) are also reported for "both accounts".
Statistic: paired difference (variant − baseline) per start in first-year net $, and in the indicator net > 0; 90 % CI by a block
bootstrap over starts (blocks of 50 consecutive starts, 2,000 draws) because starts overlap. **A variant WINS (or LOSES) only if
both CIs exclude 0 with the same sign in 2020-26 AND recent; otherwise "no detectable difference".** The bootstrap-path paired
difference in net $/yr (5 / 50 / 95 %) is printed as support, not as the rule.

## 4. Own account (no prop rules)
Legs at 3/1/3 and 10/2/1 MNQ, frames U and S, $2.50: net $/yr (calendar years), max drawdown (EOD-equity peak to the intraday
minute-path worst), worst 252-session window, by period. Restates the earlier "+$33k/yr, DD $11.9k" (inflated scaling).

## PASS — "prop is worth it" (fixed now)
Frame S, $2.50, headline rules (default product, LV1), 252-session fresh starts: for the better of {Lucid alone, both accounts}
(better = higher median net in 2020-26), median first-year net > 0 AND P(net > 0) ≥ 60 % in BOTH 2020-26 and recent.
Reported also under LV0, the add-on product, frame U and the $150 fee stress; a FAIL is reported as a FAIL.
