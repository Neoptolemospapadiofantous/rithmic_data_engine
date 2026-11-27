# 50K vs 100K vs 150K, Topstep vs Lucid Flex, and how many accounts (pre-registered 2026-11-11, before any run)

Founder: "run the 50k vs 100k vs 150k sim. also how many accounts should I buy and from where".

## Rules (web read 2026-11-11 — Topstep help centre + review aggregators; Lucid aggregators only; ASSUMED where marked)
Topstep 50/100/150K: eval target 3,000 / 6,000 / 9,000; trailing EOD MLL 2,000 / 3,000 / 4,500, locks at the start; eval consistency
50 %; no DLL modelled (optional); funded: 5 winning days ≥ $150, payout ≤ 50 % of profit, cap 5,000, 90/10; max 5 funded accounts.
Lucid Flex 50/100/150K: eval target 3,000 / 6,000 / 9,000; EOD trail 2,000 / 3,000 (sources: 3,000-3,500 — the tighter used) / 4,500,
lock start + 100; eval consistency 50 %, ≥ 2 days; funded: 5 days ≥ $150 / $200 / $250, payout ≤ 50 % of profit, min $500, cap 2,000 /
2,500 (ASSUMED) / 3,000 (ASSUMED), 90/10; max 5 accounts (ASSUMED, one source).

## Series and sizes
The 12-leg P1 mix daily $ series (path_to_300.py, size 1.0 = $300/day 2020-24), 2020-01 → 2026-11. Funded size = 0.15 × (trail / 2,000)
(the safe size measured for 50K); eval size = 2 × funded. End-of-day resolution; the worst-of-day = the close (optimistic) — stated.

## Read-outs per firm × size
(a) one account slot from every start date: P(first payout ≤ 40 sessions) and ≤ 60; (b) a 12-month run per slot (re-buy an eval after
a fail or a blown funded account, keep paying out while funded): evals bought, funded blow-ups, cash paid out (after the split),
months with a payout; (c) the number of accounts needed for $300/day = 300 × 21 / (cash per slot per month); (d) the slot's 12-month
net = cash − eval fees, fees ASSUMED Topstep $49 / $99 / $149 per eval attempt, Lucid $80 / $140 / $200.
2025-26 starts reported separately. Information for the buying decision; no PASS gate.
Program research/programs/account_size_sim.py → out/account_size_sim.txt.

## Result 2026-11-11 (after the run; rules unchanged) — out/account_size_sim.txt
Per account slot, 12 months, 2020-26 starts (worst-of-day = close, i.e. optimistic): cash after the 90/10 split / evals bought / funded
blow-ups / months with a payout / accounts for $300 a day:
Topstep 50K $6,333 / 3.4 / 1.26 / 6.5 / 11.9 · Topstep 100K $9,299 / 3.4 / 1.07 / 6.4 / 8.1 · Topstep 150K $13,459 / 3.8 / 1.35 / 6.4 / 5.6 ·
Lucid Flex 50K $6,081 / 3.7 / 1.41 / 5.9 / 12.4 · Lucid 100K $8,785 / 3.5 / 1.14 / 5.9 / 8.6 · Lucid 150K $13,682 / 3.4 / 1.06 / 6.1 / 5.5.
First payout ≤ 40 / ≤ 60 sessions: 20-30 % / 49-61 % (Topstep 50K best 30 / 61). 2025-26 starts: ≤ 60 sessions 63-74 %, cash/yr
$5.4-11.5k. Net after the assumed fees +$5.8k (50K) … +$13.0k (150K) per slot per year. 150K accounts reach $300/day with ~5.5 accounts
(fits one firm's 5-account cap + 1); 50K needs ~12 (two-plus firms).
