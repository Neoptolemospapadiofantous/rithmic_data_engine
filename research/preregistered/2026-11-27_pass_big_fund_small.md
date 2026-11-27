# Pass big, fund small — Lucid Pro 50K pipeline (pre-registered 2026-11-27, before the run)

Founder 2026-11-27: "use globex or london or asia to max full port 2 accounts a day to pass and then run our flag, momentum or all four
strategies to get payouts" → "or use new york to pass no problem" → "lets do it."

## What was already seen (stated so the verdict is read correctly)
An exploratory, unregistered run on 2021-11-26 → 2026-11 at IDEAL fills (scratch `fullport/sim.py`, same day) suggested: evaluation on
the New York flags at 2 NQ passes 44 % in a median 4 days; funded "flags 3 + 10:00 1 MNQ" is paid before a breach 82 %. This test is
therefore NOT a blind discovery on that window. What is new and decides the verdict: (a) fill slippage, (b) the founder's real budget
($300) as a hard stop, (c) the split by era, (d) a control that removes the "big evaluation" idea, (e) the unseen window 2020-01 → 2021-11-25
printed beside it (not in the verdict: NQ traded at 9-16k then, so a fixed 2 NQ is a smaller bet there).

## Data (trade lists, results unchanged)
- NY flags: `research/programs/out/flags_abkcfg_trades_filled.csv` (deployed rule config/abk_flags_config.json, 2010-07 → 2026-11-05).
- 10:00 momentum hold, cascade, weak-day long: the walk-forward lists used on 2026-11-26 (hold_m1_1000, so_cascade__full, weak_day_long__full).
- Points → dollars: $2 a point per MNQ, $20 per NQ. Cost $5 per NQ round trip (0.25 pt) is already in every figure.

## Account rules (Lucid Pro 50K — the rules proved in research/lean/prop_rules, checked against payout_sim.hpp 2026-11-26)
Evaluation: +$3,000 before the $2,000 end-of-day trailing loss (locks at +$100); $1,200 daily loss limit ends the day at −$1,200;
passes the moment the closed balance reaches the target. Funded: same loss rule; payout when balance > $2,100, cycle profit ≥ $500,
best day ≤ 40 % of the cycle, payout = min($2,000, balance − $2,100) ≥ $500; the trader keeps 90 % → a first payout is worth ≤ $1,800.

## The pipeline (one start = one attempt at a first payout)
Budget $300. Buy an evaluation (fee F); trade it with the NY flags at the EVALUATION size; fail → buy the next one the following session
if the budget still covers F; pass → the funded account trades the FUNDED book from the next session; funded breach → back to buying
an evaluation. Stop at the first payout, or when the budget cannot buy another evaluation (bust), or 12 months after the start.
Starts: every NY session 2021-11-26 → 2025-11-05 (each has ≥ 12 months of data).
Net of a start = $1,800 × (first payout ÷ $2,000) − fees paid when paid within 12 months, else −fees paid.

## Slippage
S0 none (shown). **S1 (verdict): 1 tick worse on every entry and every stop exit** → flags −0.25 pt a trade, −0.50 pt when the exit is a stop;
hold / cascade / weak-day −0.50 pt a trade. S2: 2 ticks each (double).

## Cells (4, Holm over them)
Evaluation = NY flags, deployed target, **2 NQ** in all four. Funded book (MNQ):
A flags 3 + 10:00 hold 1 · B all four 1/1/1/1 · C all four 3/1/3/1 · D flags 3 only (the only one a single executor can trade today).

## Verdict per cell — PASS needs all, else FAIL
1. At S1, fee $50: P(first payout within 6 months, inside the budget) ≥ 50 %.
2. At S1: mean net per start > 0 at fee $50 AND at fee $103.20 (list price: only 2 attempts fit in $300).
3. Era: rule 1's P ≥ 35 % and mean net > 0 (S1, $50) in BOTH start groups 2021-11-26 → 2023-12-31 and 2024-01-01 → 2025-11-05.
4. The split matters: rule 1's P is ≥ 10 points above the SAME pipeline with the evaluation traded at the funded book and size (control).
5. S2, fee $50: mean net per start > 0.
Starts overlap heavily, so no p-value is claimed; Holm is applied to nothing numeric here — the count of cells is stated instead and a single
passing cell out of four is reported as "1 of 4", not as a discovery.

## Printed without a verdict
Evaluation at 1 NQ and 4 NQ; fee $80; the unseen starts 2020-01-02 → 2021-11-25; bust rate; median months to the payout; evaluations bought.
The overnight-session evaluation is NOT tested here: its replay (+$15 a trade) and its dry record (−$25 a trade, 124 trades) disagree.

Program research/programs/pass_big_fund_small.py → out/pass_big_fund_small.txt. One run (SMOKE=1: counts only). No rule or config changes after.
