# 2026-11-03 — the 25K multi plan under Tradeify Growth's OFFICIAL rules (queue item 20)
Written BEFORE the run. Official (help.tradeify.co, read tonight): end-of-day trailing $1,000 in eval and funded, DLL $600 = pause (not a
fail), eval target $1,500, no eval consistency; funded: floor locks at start + $100 once the EOD balance reaches +$1,100 (payout_sim's
assumption), payout when balance ≥ $26,500, 5 profitable days ≥ $100 per cycle, best day ≤ 35 % of the cycle's profit, amount
min($1,000, 50 % of profit), min $250. $59 per evaluation, $300 budget (5 attempts), 12 months, starts every 5th session 2019-01 → 2025-10.
Plan as config/prop25k_multi_config.json: EVAL one position at a time (earliest entry) of the 10:00 pair 1R (pdm_mom/pdm_gap), the
opening drive (so_cascade walk-forward trades) and the weak-day long, 4 MNQ each; FUNDED gap retest 0.75R (hw_gap_or_retest_rr075_s1)
2 MNQ. Volatility sizing (multi_atr_ref 307) ⇒ every trade in points × 307 / that day's ATR (edge_lab's 1.0-pt cost scales with it).
Rows: official rules; the OLD assumption (intraday trailing incl. open profit, DLL fail) for comparison; official rules with each leg's
edge kept 50 % (per-year centring). No bar — this replaces the plan's quoted numbers.

## Results (appended) — out/growth25_official.txt (2019-24 | 2025-26 starts; ≤ 3 mo / never paid in 12 mo / EV per start)
| assumption | 2019-24 | 2025-26 |
|---|---|---|
| OFFICIAL rules (EOD trail, DLL pause) | 41 % / 47 % / +$770, median 2.0 mo when paid | 53 % / 47 % / +$736, median 1.1 mo |
| intraday trail (the payout_sim.hpp assumption) | 0 % / 100 % | 0 % / 100 % |
| official, funded 1 MNQ | 7 % / 21 % / +$958 | 24 % / 68 % / +$122 |
| official, edge kept 50 % | 32 % / 56 % / +$305 | 47 % / 53 % / +$399 |
| official, edge kept 34 % | 28 % / 56 % / +$288 | 32 % / 68 % / +$306 |
| zero-edge control | 21 % / 74 % / −$39 | 32 % / 68 % / +$233 |
- Under intraday trailing the 4-MNQ eval could never pass (the open profit lifts the floor before the dip). The official end-of-day rule is
  what makes this plan possible at all. The earlier 25K sims must already have used EOD; payout_sim.hpp's Growth rows are the outlier.
- Honest Growth 25K figure: ≈ 30-40 % paid within 3 months, and **about half of all $300 budgets never get paid within a year**. The plan beats a
  zero-edge book by ~10-20 points. With 2 MNQ funded it is faster but loses more budgets; 1 MNQ funded is slow.
