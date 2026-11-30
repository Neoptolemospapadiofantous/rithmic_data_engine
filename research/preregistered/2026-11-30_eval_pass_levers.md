# Levers on the evaluation pass rate (2026-11-30)

Founder 2026-11-30: "we want to make sure we have more than a 50%-50% of passing … how can we increase that".
The live evaluation (Tradeify Growth 50K): NY 1-minute flags, gap side, ≤ 2 a day, 20 MNQ ($40/pt), skip a flag whose stop is
over 30 pts, exit at the pass price, day flatten at −$1,100, $2,000 end-of-day trailing room (locks at +$100), target +$3,000.

Program research/programs/eval_pass_levers.py → out/eval_pass_levers.txt. Method = lucid_eval_pass_exit.py (each flag replayed on
1-minute bars, the day limit checked inside the trade, parity check against the list first), on the refreshed list
(edge_lab_live/flags_abkcfg_trades.csv, to 2026-11-26) and its bar cache. Cost per flag: 0.91 pt commission + 1 tick entry, + 1 tick on a
stop. Pass price = remaining $ ÷ ($ per point) + 1.5 pts.

Variants (all with the pass exit):
- LIVE: 20 MNQ, skip stop > 30
- CAP25 / CAP20 / CAP15: skip stop > 25 / 20 / 15
- W1100: LIVE, entries before 11:00 only
- S10: 10 MNQ, skip stop > 30 (needs 150 pts)
- RISK800 / RISK600: no skip, MNQ = min(20, floor(R ÷ (stop × $2))), at least 1

Starts: MAIN 2021-11-26 → 2025-10-31, RECENT 2025-11-03 → 2026-09-30 (every session a start; an evaluation still open at the end
of the data is left out). RECENT is about 2-3 independent windows.

Decision rule, fixed before the run: a variant is RECOMMENDED only if its pass rate beats LIVE by ≥ 5 points on MAIN AND on RECENT,
and its median sessions to pass is ≤ LIVE + 5. Otherwise LIVE stays. A recommendation goes to the founder; nothing here changes a config.
