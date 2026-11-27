# 2026-11-03 — higher PF and same-or-lower drawdown for the prop portfolio (route 1): which book?

Written BEFORE the run. Founder: "1 [many prop accounts] is what we want but we need to improve our PF and keep as much or reduce our
drawdown". Levers not yet put through the account sim: dropping the weak-day long (PF 1.19, no stop, 95 % 1-yr DD ≈ $5.9k per micro) and
the high-PF form of the 10:00 pair (only on days VIX fell OR the trade agrees with the 09:30 gap — the two pre-open filters of
pf25_search.md, fixed there, not re-chosen here). Program `research/programs/pf_dd_books.py` (account code = three_a_day.py's, DLL fix,
real cost 1.36 + 0.5 on stops at each day's price, Lucid Flex 50K rules).

## Books (first signal of the day in the eval; funded leg as listed)
M      eval 3 MNQ first-of(pair, cascade, weak) | funded 2 MNQ gap retest 0.75R            (the plan)
M-w    eval 3 MNQ first-of(pair, cascade)       | funded 2 MNQ gap retest 0.75R            (drop weak-day)
P      eval 3 MNQ pair only                     | funded 2 MNQ gap retest 0.75R
PH     eval 3 MNQ pair on VIX-fall/gap-agree    | funded 2 MNQ gap retest 0.75R            (high-PF pair)
PHG    eval 3 MNQ first-of(pair-H, gap retest)  | funded 2 MNQ gap retest 0.75R
PH-f   eval 3 MNQ pair-H                        | funded 2 MNQ pair-H                       (high-PF in both phases)
Also eval at 4 MNQ for PH / PHG (fewer trades → may need size), funded unchanged.

## Measured (2011-24 and 2025-26)
Per trade on the eval book at 1 MNQ: PF, win rate, trades/yr, max drawdown. Account (start every 5th session, 12 months, edge kept 100 / 50 /
0 %): P(paid ≤ 3 months), never paid, EV per start; and the 5-ACCOUNT portfolio (staggered a week apart): mean / median net, % losing.

## Read (fixed now)
A book REPLACES M only if, at edge kept 50 % in BOTH 2019-24 and 2025-26: its eval PF ≥ M's + 0.15, its eval max DD at 1 MNQ ≤ M's, AND the
5-account portfolio's median net ≥ M's and its losing share ≤ M's. The zero-edge control must not show the same improvement.

## Results (appended after the run)
Run 2026-11-03 ~10:30 ET as written. Output `research/programs/out/pf_dd_books.txt`.

**No book replaces M by the pre-registered bar — but one comes close and is the clear PF / drawdown candidate: PHG** (eval = the
high-PF 10:00 pair [VIX fell or trade agrees with the gap] or the gap retest with its take/skip model, first of the day, 3 MNQ; funded
= gap retest 0.75R, 2 MNQ).
| | eval PF / max DD at 1 MNQ, 2011-24 | 2025-26 | half edge 2019-24: ≤3mo / never / EV ‖ 5 accts median / losing | half edge 2025-26 (6-month windows) |
|---|---|---|---|---|
| M (plan) | 1.10 / $16,558 (174/yr) | 1.49 / $4,092 | 34 / 32 / +460 ‖ +1,011 / 30 % | 53 / 22 / +427 ‖ +851 / 21 % |
| **PHG** | **1.34 / $5,544** (73/yr) | 1.29 / **$1,637** | 18 / **21** / **+690** ‖ **+3,489 / 20 %** | 28 / 36 / +305 ‖ +852 / 39 % |
| M-w (drop weak-day) | 1.09 / $15,527 | 1.17 / $1,882 | 25 / 46 / +213 | 42 / 36 / +306 |
| P / PH (pair only / high-PF pair only) | 1.10-1.14 / ~$5k (44-49/yr) | 1.33-1.47 / $0.7-1k | 0-1 % paid ≤ 3 mo — too few trades to reach the target | worse |
PHG triples the eval PF's distance above 1 (1.10 → 1.34) and cuts the eval drawdown to a third over 2011-24 (to 40 % in 2025-26). On the
account it is much better in 2019-24 (never paid 32 → 21 %, 5-account median +$1,011 → +$3,489, losing 30 → 20 %), and its zero-edge
control is NOT better than M's (never paid 63 vs 62 %), so the gain is edge, not lottery shape. It FAILS the bar on 2025-26: its PF there
is below M's (1.29 vs 1.49 — the weak-day long had a strong 2025-26) and more 5-account portfolios lose (39 vs 21 %); 2025-26 is only ~3
independent quarters of 6-month windows. It is slower to the first payout (18 vs 34 % within 3 months) — fewer trades.
Single high-PF legs alone (P / PH) hold PF and drawdown but trade too rarely to pass an evaluation (0-11 % paid within 3 months).
