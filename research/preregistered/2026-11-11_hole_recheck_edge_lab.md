# The 2026 hole filled, for every readiness setup — edge_lab re-run (pre-registered 2026-11-11)

Founder: "we do 1-2". hole_recheck (2026-11-10) covered arm F flags, weak-day and cascade only. This covers the 18 setups of
scripts/readiness.sh and, as a second table, every NQ / ES spec in data/readiness/all/specs that has a report today.
Program: research/programs/hole_recheck_edge_lab.sh + .py → out/hole_recheck_edge_lab.txt. Written BEFORE any run.

## Method
The research cache data/edge_lab/cache is NOT modified. A second data directory on the second drive
(/media/theone/381C48C51C48803C/databento_20261110/edge_lab_filled/) holds the hole-filled NQ.csv / ES.csv built by hole_recheck.py and
links to the cache's other files. The same spec files (data/readiness/specs/*.json, ids <id>__full, no 2024-12 cut) are run twice with
build-exp/edge_lab run --trades: `--data data/edge_lab` (as is) and `--data <filled>`, each into its own scratch output directory.
Limits known in advance: new rows carry buy volume 0 and NQ.book.csv has no hole days, so setups that use order flow gain no trades in
the hole; quarterly expiry Fridays still have no RTH bars.

## Reported per setup
All-gates verdict both ways; walk-forward trades, net pts/trade and t both ways; 2025-26 trades and net pts/trade both ways; the hole
months alone (2026-03-20 → 2026-09-18): trades, net pts/trade, t.

## Verdict rule (fixed now)
A setup HOLDS if its all-gates verdict is unchanged AND its 2025-26 net pts/trade keeps its sign with the hole in. CHANGED otherwise
(named, with which gate moved). Summary line: how many of the 18 hold; the pooled hole-months net pts/trade of the setups that PASS all
gates, with t — descriptive.
