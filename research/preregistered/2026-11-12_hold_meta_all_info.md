# "All the information we have" on the 10:00 hold — edge_lab meta (pre-registered 2026-11-12, before any run)

Founder: "if we get an amazing entry based on all the information we have we should be able to do it" ($300/day on one 50K).
Test = edge_lab `meta` on research/programs/inputs_hold/hold_m1_1000.json with --book --page (every feature the lab has at the signal:
move, gap, overnight range/position/break, VWAP and SD bands, room to yesterday's extreme, pullback, yesterday's IBS/return/range, trend
vs SMA50, VIX, order flow and book (2023+), ES confirmation, weekday, events, the ORB page's 12 reads). Each January a model fit on
EARLIER years only predicts the year's trades; take when > 0. PASS = edge_lab's own meta gates (better per trade; beats random skip
≥ 95 %; beats shuffled-label models ≥ 95 %; better in ≥ 2 of 3 eras incl. 2023-26 with the ridge also better; higher prop fee).
Also read: the model's TOP-third trades' win rate and R — the "amazing entries" — against the rest. → out/hold_meta/.

## Result 2026-11-12 (after the run; rules unchanged) — out/hold_meta/reports/hold_m1_1000__meta_page_book.md
FAIL at IMPROVES. All 36 features, walk-forward: takes 164 of 239 signals at +30.10 pts/trade vs the base's +34.18 (PF 2.09 vs 2.32) —
the model's picks are WORSE than taking every signal. Top-8 refit +35.09 vs +34.18 but fails the random-skip control. Only 1 feature
(room to yesterday's extreme) helps in 2 of 3 eras beyond shuffled labels; order flow, book, VIX, gap, levels, structure, weekday add
nothing. The extra information does not find better 10:00 entries.
