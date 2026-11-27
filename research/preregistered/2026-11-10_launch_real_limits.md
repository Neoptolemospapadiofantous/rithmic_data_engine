# Launch plan with what is actually deployed (pre-registered 2026-11-10)

Founder: "test all" (after the review of the six launch dry books). Program research/programs/launch_real_limits.py →
out/launch_real_limits.txt. Written BEFORE the run; never edited after (dated addenda only).

## Engine
abk_allfirms.py / abk_combo.py logic (abk_monthly_firms.py sim, MODE=path minute-by-minute open loss), FLAGS_CSV=flags_abkcfg_trades.csv,
legs at today's ATR, $5/contract. Accounts: Lucid Flex 50K at flags/W/K = 3/1/3 MNQ, Elite Trader Funding EOD 50K at 2/1/2 MNQ.
Periods 2010-19 / 2020-26 / 2025-26. Each account restarts with a new evaluation after a breach; fees as in abk_allfirms PRICE.

## Variants
1. As the sweep (the tuples in abk_monthly_firms / abk_allfirms).
2. Per-leg daily flatten as deployed (config/{lucidflex,etfeod}_abk_*_config.json daily_loss_flatten): flags −1300 / −850,
   cascade −1200 / −800, weak −1500 / −1500 ($). Each leg on its own minute path ($ = 2 × qty × path − $5 × qty × trades);
   when a leg's path first reaches its value the leg is flat AT that value for the rest of the day (fill at the threshold, no
   slippage — optimistic by the fill) and takes no more trades. The day's closed P&L and the combined worst open loss use the
   capped legs.
3. ETF real EOD rules (elitetraderfunding.app/help/how-the-end-of-day-plan-works, read 2026-11-10), on top of variant 2:
   - daily loss limit $1,100 from the prior day's end balance, open losses count, a breach FAILS the account (hard), in the
     evaluation and funded until the drawdown locks (realised profit ≥ DD + $100 → floor = start + $100, DLL removed);
   - payouts: cycle caps $1,250 / $1,500 / $1,750 / $2,000 (then $2,000), min $100; cycle 1 needs 8 Active Trade Days, later
     cycles 10; an ATD = a day in the cycle with realised P&L ≥ $250 AND ≥ 30 % of the cycle's best day (checked at the
     request, so a later big day can disqualify earlier small ones); the safety net start + DD + $100 must be reached and the
     withdrawal cannot take the balance below it; 100 % split; eval target $3,000, ≥ 5 days.
4. Lucid Flex with its modelled rules + variant 2's limits.

## Report
Per account and the combo (union of months with a payout; net = payouts − fees): % months paid, payouts/yr, blowups/yr,
net $/yr, longest gap (months) — for variants 1, 2, 3 (ETF) / 4 (Lucid).

## PASS — "the plan holds"
Combo Lucid (variant 4) + ETF (variant 3): ≥ 55 % of months paid AND net > 0 in each of 2010-19, 2020-26, 2025-26.
