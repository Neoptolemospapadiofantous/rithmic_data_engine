# 2026-11-03 — making the first payout faster: products and funded books, on the corrected simulator

Written BEFORE the run. Founder: "re-evaluate, we can make it faster, test ideas". Program `research/programs/speed_levers.py`
(three_a_day.py's legs + DLL-fixed day logic; half edge for the read; start every 5th session, 12 months; same trades for all).

## Products (rules from scratch firms2/products.py, 2026-11-02, third-party / to confirm; ASSUMED where marked)
FLEX: Lucid Flex 50K as the plan (eval $3k / $2k EOD / 50 % consistency / 2 days; funded 5 days ≥ $150, 50 % of profit, cap $2k, min $500,
  lock +$100 after the 1st payout). Fee $45 (50 % code), 4 attempts.
PRO: Lucid Pro 50K (eval $3k / $2k EOD / DLL $1.2k, 1 day, no consistency; funded: payout when balance ≥ start + $2,100 buffer and the
  cycle made ≥ $500 with best day ≤ 40 % of the cycle; amount = profit above the buffer, caps $2k then $2.5k; floor locks at +$100 once
  ≥ +$2,100). Fee $62 (50 % code), 4 attempts.
DIRECT: Lucid Direct 50K, INSTANT (no evaluation): funded $2k EOD, DLL $1.2k; first payout when profit ≥ $3,000 (then ≥ $2,500 per cycle)
  with best day ≤ 20 % of the cycle; amount ASSUMED 50 % of profit, cap $2k, min $500. Fee $168 (50 % code on $335), 2 purchases.
Sizes: FLEX eval 3 / funded 2; PRO eval 3, 5 / funded 2, 4; DIRECT 2, 3 MNQ.

## Funded books (on FLEX and DIRECT)
G = gap retest 0.75R (the plan) · E = the eval book (first-of pair, cascade, weak) · GP = first-of(gap retest, pair) · GE = first-of(gap
retest, pair, cascade, weak). The idea: more trading days → the 5 qualifying days come sooner.

## Read (fixed now)
Measured: P(first payout ≤ 2 / 3 / 6 months), never paid in 12 months, EV per budget, at half edge, 2019-24 and 2025-26 (6-month windows),
plus the zero-edge control. A lever is FASTER only if P(≤ 3 months) rises ≥ 5 points in BOTH periods versus FLEX + G, with never-paid not
up more than 5 points and EV not lower.

## Results (appended after the run)
Run 2026-11-03 ~13:45 ET as written (out/speed_levers.txt) + a phase split added after.

**No lever is faster by the bar — FLEX eval 3 / funded 2 gap retest stays.** Half edge, ≤2 / ≤3 / ≤6 months, never paid:
| setup | 2019-24 | 2025-26 |
|---|---|---|
| **FLEX + G (the plan)** | **15 / 34 / 59, never 32 %** | **39 / 53 / 78, never 22 %** |
| FLEX + GP (funded gap retest or pair) | 14 / 30 / 46, never 36 % | 44 / 56 / 78, never 22 % |
| FLEX + E or GE (eval book funded) | 14-18 / 27-31 / 35-37, never 63-65 % | 19-31 / 19-33, never 67-81 % |
| PRO 3/2 · 5/4 | 0-11 / 3-16 / 17-21, never 64-79 % | 6-42 / 19-47, never 53-81 % |
| DIRECT instant 2 · 3 MNQ | 0-16 / 3-28 / 23-44, never 31-54 % | 11-33 / 22-42, never 58-78 % |
Instant (Lucid Direct) is NOT faster: its first payout needs +$3,000 with no day above 20 % of it — about as long as an evaluation plus a
Flex cycle, with no cheap retry. PRO's $2,100 buffer delays the first payout. Funding with the bigger eval book raises EV in the good paths
but blows up far more accounts. Only GP is faster in 2025-26 (+3 points) and it is slower in 2019-24.
**Where the time goes (FLEX + G, half edge):** eval pass median ~1.0 month, then funded → first payout median ~1.0 month; the ~3-month
median comes from failed attempts (re-buys). The floor is ~2 months when the first attempt passes.
