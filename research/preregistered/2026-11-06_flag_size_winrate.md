# 2026-11-06 — Size by the recent win rate (written before the run)

Founder: "size up with the win rate". Base = arm D's gap-side flags (out/flag_battery2/base_feat.csv), in time order. Recent win rate =
share of target hits among the last 20 flags from EARLIER sessions (trades the same day are left out — they may still be open).
HOT = that rate ≥ the median of all its earlier values (expanding; first 60 flags unsized = $130). Read-only;
research/programs/flag_size_winrate.py. Contracts = round(risk ÷ (stop at today's ATR × $2)), 1-20 MNQ.
W1 SIZE UP WHEN HOT: $260 when HOT, $130 otherwise.
W2 SIZE UP WHEN COLD: $260 when not HOT, $130 otherwise (battery 10 saw better days after losing streaks — a post-hoc hint, tested here).
W3 CONTROL: flat $195 (≈ the same average risk).
Trade level: $ per session (today's cost) vs W3, 2019-22 and 2023-26, paired session bootstrap.
PASS (each of W1, W2; p ≤ 0.025): $ per session vs W3 > 0 in BOTH eras, bootstrap p ≤ 0.025 on 2019-26; AND on the Lucid Flex 50K
(alone and M · M · C · F, 50 % edge) P(never paid) not higher than W3 and the current best ($130) in either period.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/flag_size_winrate.py → out/flag_size_winrate.txt). **Both FAIL.**
Flags after a HOT spell are better per trade in both eras: +0.455 vs +0.297 R (2019-22), +0.386 vs +0.165 (2023-26); win rate 18 vs 16 %,
15 vs 14 % (the gain is bigger winners, not more of them).
W1 size up when hot: $ per session vs flat $195 +6.52 / +2.79, p 0.061 (bar 0.025) → FAIL; on the account worse than flat: alone never
paid 91 / 100 % vs 74 / 100 %, M · M · C · F 8 / 27 % vs 7 / 27 % (current $130: 6 / 27 %).
W2 size up when cold: −5.61 / −3.93 $ per session, p 0.94 → FAIL (battery 10's post-hoc hint does not hold as a sizing rule).
Seen, not adopted: the hot/cold split is the first conditioning today with the same sign in both eras on R per trade; it misses its p
bar and loses on the account. A forward watch (column on /flags: last-20 win rate vs its median) costs nothing; nothing trades on it.
