# 2026-11-03 — Lucid Flex 50K vs 100K vs 150K per account slot (payout performance, round 2)

Written BEFORE the run. Founder focus: "improve the performance of the payouts". payout_levers_flex.md showed the money scales with the
number of accounts, and Lucid caps a household at 5 funded accounts — so the next lever is what one SLOT earns. Rules from third-party
review sites today (to confirm with Lucid): Flex 100K target $6,000 / EOD trail $3,000 / payout cap $2,500; 150K $9,000 / $4,500 / $3,000;
50 % eval consistency, 2-day minimum, 5 profitable days per payout, 90/10, 50 % of profit per request. ASSUMED (not found online):
qualifying day $150 / $200 / $250, minimum payout $500 on all, floor locks at start + $100 after the first payout as on the 50K,
DLL pause $1,200 / $2,400 / $3,600, fee $90.30 / $180 / $270 (≈ proportional), budget = 4 fees per slot.
Same book, trades, volatility sizing and code as research/programs/payout_levers_flex.py (account(), base levers: take 50 %, no ladder).
Sizes: 50K eval 3 / funded 2 (the chosen cell); 100K eval {5, 6} / funded {3, 4}; 150K eval {8, 9} / funded {5, 6}.
Edge kept 100 / 50 %, 2019-24 and 2025-26, start every 5th session, 12 months. Program `research/programs/flex_size_tiers.py`.

## Read (fixed now)
Per slot: ≤3-month odds, never paid, EV (paid − fees), EV per $ of fee. A bigger tier is RECOMMENDED only if, at edge kept 50 %, its best
pre-listed size raises EV per slot in BOTH periods without raising never-paid by more than 5 points. The fee assumption is the weak
point: also report the fee at which the bigger tier's EV equals the 50K's.

## Results (appended after the run)
Run 2026-11-03 ~07:50 ET. Output `research/programs/out/flex_size_tiers.txt`.

**NOT recommended — the 50K is the best slot; bigger tiers lose on every reading at half edge.** (≤3 mo / never / EV per slot)
| tier, size | 2019-24 (edge kept 50 %) | 2025-26 |
|---|---|---|
| **50K 3/2** | 40 / 16 / **+703** | 47 / 24 / **+415** |
| 100K best (5/3) | 32 / 45 / −2 | 44 / 26 / +349 |
| 150K best (9/5) | 47 / 45 / −219 | 53 / 44 / +340 |
Even at the full measured edge the bigger tiers make less per slot in 2019-24 (+600-695 vs +1,375), and they never pay 27-41 % of the time.
Why: the trailing drawdown does not grow with the account (50K $2,000 → 100K $3,000 → 150K $4,500 for 2× / 3× the target), so at the
size needed to reach the bigger target in time the account blows up much more often. Fee break-even: none — the 100K at 5/3 PAYS LESS
than the 50K before fees (≈ $718 vs $1,064 per slot at half edge), so no discount makes it better. The fee and the qualifying-day amounts
were assumptions; the result does not depend on them. Keep the 5 slots on Flex 50K.
