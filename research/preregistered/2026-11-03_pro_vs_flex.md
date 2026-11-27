# 2026-11-03 — Lucid PRO 50K (existing config, 8/6) vs Lucid FLEX 50K (3/2) on the multi book (queue item 27)
Written BEFORE the run. Pro rules as in config/lucid50_multi_config.json's comment: $3,000 target, $2,000 EOD trail stopping at $50,100,
DLL $1,200 pause, no eval consistency, 1-day pass; funded: payout once the balance ≥ $52,100 buffer + $500 cycle goal with best day ≤ 40 % of
the cycle; amount = min(cap $2,000 then $2,500, profit above the buffer) × 0.9; floor locks at $50,100 once the EOD balance ≥ $52,100.
Price ASSUMED $100 per evaluation, budget ~$360 (3 attempts). Pro sizes 8/6 (the config) and 3/2, 5/4; Flex at 3/2 from head_to_head.py.
Edge kept 100 / 50 %. Read: ≤ 3-month odds, never paid, EV — which config to run.

## Results (appended) — out/pro_vs_flex.txt (≤ 2 mo / ≤ 3 mo / never paid / EV; 2019-24 | 2025-26)
| setup | edge as measured | edge kept 50 % |
|---|---|---|
| Lucid PRO 50K 8/6 (existing config) | 43/47/53/+1,696 · 53/53/47/+1,952 | 38/40/60/+996 · 41/41/59/+1,787 |
| Lucid PRO 50K 5/4 | 21/27/68/+1,215 · 44/44/56/+1,054 | 14/18/77/+116 · 44/44/56/+698 |
| Lucid PRO 50K 3/2 | 2/10/33/+1,490 · 12/26/68/+464 | 0/3/63/+311 · 9/21/76/+98 |
| **Lucid FLEX 50K 3/2** | 26/47/9/+1,439 · 44/59/3/+778 | 17/39/16/+730 · 41/53/18/+440 |
Two different bets:
- PRO 8/6 is a lottery ticket. When it pays it pays fast and big: ≤ 2 months 38-53 % and the highest EV, because Pro payouts are larger.
  But **about half to 60 % of budgets never get paid**.
- FLEX 3/2 is the steady option. It reaches the same ≤ 3-month odds (39-59 %) and only **9-18 % of budgets never pay**, but the first payout is
  slower (≤ 2 months 17-44 %) and smaller.
- Smaller Pro sizes are worse on every measure: Pro's $2,100 buffer needs size.
For "paid ASAP with the most certainty": Flex 3/2. For "highest expected money, accepting a coin flip on the budget": Pro 8/6. Founder's call.
