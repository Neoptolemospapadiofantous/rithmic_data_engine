# 2026-11-03 — the ORB that passed (15-min opening range, gap side) in the prop books

Written BEFORE the run. Founder: "what about the orb it didn't pass?" The gap-side 15-min ORB DID pass readiness (orbx15_gap_pr t 4.14,
PF 1.32; VIX-filtered vx_orbx15_gap_vixc5 PF 1.58 / holdout 1.62; rg_orbx15_gap_vixfall PF 1.51) but was left out as redundant with the
gap retest (0 % direction disagreement). Never tested on the account. Program `research/programs/orb_in_books.py` (= pf_dd_books.py's
code, DLL fix, real cost, Lucid Flex 50K, half edge for the read).

## Books
M · PHG (both from pf_dd_books.md) · M+O: eval first-of(pair, cascade, weak, ORB15gap) · PHGO: eval first-of(pair-H, gap retest, ORB15gap) ·
PHGOv: as PHGO with the VIX-filtered ORB (vx_orbx15_gap_vixc5) · Fo: book M eval, funded = first-of(gap retest 0.75R, ORB15gap) at 2 MNQ ·
OV-eval: eval = VIX-filtered ORB alone (3 MNQ), funded = gap retest.
## Read (fixed now, same bar as pf_dd_books.md)
A book REPLACES M (or PHG as the dry-run alternative) only if at half edge in BOTH 2019-24 and 2025-26: eval PF ≥ M + 0.15, eval max DD
≤ M's, 5-account median ≥ M's and losing share ≤ M's; zero-edge control not improved the same way.

## Results (appended after the run)
Run 2026-11-03 ~12:20 ET as written. Output `research/programs/out/orb_in_books.txt`.

**ORB does not improve any book — nothing replaces M or PHG.** At half edge (≤3 mo / never / EV ‖ 5-account median / losing):
| book | 2019-24 | 2025-26 |
|---|---|---|
| M (plan) | 31 / 33 / +430 ‖ +1,011 / 31 % | 53 / 22 / +427 ‖ +851 / 21 % |
| PHG | 18 / 21 / +698 ‖ +3,488 / 20 % | 28 / 36 / +305 ‖ +852 / 39 % |
| M + ORB15 gap | 30 / 45 / +346 ‖ +368 / 44 % | 33 / 67 / +336 ‖ −1,716 / 64 % |
| PHG + ORB15 gap | 16 / 32 / +403 ‖ +654 / 33 % | 31 / 64 / −4 ‖ −1,806 / 64 % |
| PHG + VIX-filtered ORB | 15 / 32 / +445 ‖ +2,622 / 32 % | 28 / 64 / +81 ‖ −978 / 68 % |
| M eval, funded = gap retest or ORB | 40 / 40 / +494 ‖ +825 / 39 % | 53 / 36 / +702 ‖ −46 / 54 % |
| VIX-filtered ORB alone in eval | 0 / 72 / −66 | 6 / 72 / −95 |
Why: the ORB-15 gap trade is the gap retest's day and direction with a worse entry (it buys the breakout, the retest buys the pullback);
adding it adds trades to the same bet, raising variance against the $2,000 trail. The VIX-filtered ORB alone has a good PF (1.47 / 1.65)
but only ~26 trades a year — too few to pass an evaluation. The plain either-way ORB (the old live strategy) failed readiness long ago.

## Amendment 1 (founder: "the 5m orb?"; written before run 2)
Same code and bar. Books: M5c = book M with so_cascade REPLACED by cascade_orb5_beyond (cascade only when price is beyond the 5-min
opening range; readiness t 4.35, holdout PF 1.25); M+5 = book M + orbx5_gap (5-min ORB gap side; holdout PF 0.97) in the eval;
PHG5 = PHG + orbx5_gap.
Run 2 (Amendment 1, out/orb5_in_books.txt): **the 5-min ORB does not help either.** Half edge (≤3 mo / never / EV ‖ 5-acct median / losing):
M 32 / 33 / +458 ‖ +893 / 31 % (2019-24), 47 / 25 / +422 ‖ +551 / 20 % (2025-26). M5c (cascade only beyond ORB-5): 25 / 45 / +261 ‖ +414 / 43 %
and identical to M in 2025-26 — the filter removes good 2019-24 cascade days. M+5 (add 5-min ORB gap): never-paid 33 → 44 % and 25 → 53 %.
PHG5: never-paid 22 → 41 % (2019-24) and 31 → 42 %. Same mechanism as the 15-min ORB: more trades on the gap-direction bet.
