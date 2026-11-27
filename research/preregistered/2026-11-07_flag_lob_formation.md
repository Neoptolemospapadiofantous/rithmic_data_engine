# 2026-11-07 — The LOB while a GOOD flag forms (written before any data is looked at)

Founder: "can we check with all the tick data we have lob how that is happening in real time. from good flags." The 2026-11-06
MBO study looked at the book only AT the break (nothing passed). This one reconstructs the full book DURING the pole and the
flag consolidation and asks what a target-hit flag's formation looks like in real time vs a stopped one's.

## Trades and data
Arm-D gap-side wick-flag trades from the base replay (research/programs/out/flag_pullback/nq_break.csv, the strategy's own
code) inside the MBO archive (/home/theone/Desktop/bot/data/raw/mbo, Databento GLBX NQ.c.0 MBO, 2023-03 → 2026-03). The pole
and flag windows in minutes come from the replay's FEAT row (tf, pole_bars, flag_bars, entry minute; pole top = entry −
flag_bars × tf minutes, pole start = that − pole_bars × tf). ET wall clock → UTC as in mbo_flag_break.cpp; trades whose windows
are not fully inside the MBO day are excluded and counted.

## Features (all computable in real time during the window — no look-ahead; longs mirrored for shorts)
POLE window: (a) POLE_DELTA = aggressor volume in the trade's direction ÷ all volume; (b) POLE_EFF = |price change| ÷ total
volume (points per 100 lots); (c) POLE_EXH = aggressor share in the LAST 20 % of the pole's volume vs the first 80 %
(exhaustion); (d) POLE_PULL = size pulled (cancels − adds) at the pole's top 3 far-side levels during the pole.
FLAG window: (e) FLAG_DELTA = aggressor share ÷ all (counter-flow expected; a good flag's pullback is NOT sold hard);
(f) FLAG_ABSORB = volume executed at the flag's extreme 2 ticks ÷ the largest displayed size there (iceberg / absorption);
(g) FLAG_CANCEL = share of far-side depth within 5 ticks of the flag extreme that is cancelled during the window (the book
running away); (h) FLAG_IMB_DRIFT = change in (same-side − far-side) depth within 10 ticks of mid, first half → second half;
(i) FLAG_TOUCH = times the flag extreme trades vs window minutes (defence); (j) FLAG_SPEED = prints per second vs the pole's.
## Outcome and test
Outcome = the replay's own result (target vs stop; eod counted separately). Net R per trade at today's cost as in
flag_pullback_score.py. DISCOVERY 2023-03 → 2024-09, CONFIRMATION 2024-10 → 2026-03. Per feature: tercile cuts on discovery,
top − bottom R/trade (Welch), BH-FDR q 0.05 across the 10 features in discovery. PASS = FDR-significant in discovery AND the
same sign with p ≤ 0.05 in confirmation AND the kept tercile's total R ≥ all trades' total R. ~300 trades expected (the 11-06
study scored 301): if a period holds < ~100, the verdict is "too small to conclude", stated plainly. This is a measurement of
what good flags look like in the book — a PASS becomes a hypothesis for its own gating test, not a live filter.

## Results
(appended after the run)
Run 2026-11-08 (flag_lob_form_trades.py 268 windows → mbo_flag_form.cpp over the 37 MBO months →
out/flag_lob_form/features.csv; flag_lob_form_score.py → out/flag_lob_form_score.txt; 232 scored, 36 without a matched
outcome / not ok). Discovery 122 trades +0.314 R, confirmation 110 +0.334 R.
**0 of 10 features pass.** No feature is FDR-significant in discovery. Two are the same sign in both periods without reaching
the bar: FLAG_ABSORB (+0.88 disc / +1.52 conf, conf p 0.028 — volume at the flag extreme vs the size shown, i.e. hidden
absorption) and FLAG_IMB_DRIFT (+0.82 / +0.86, neither significant). Signs flip between periods on 4 of 10. Medians, target
vs stop: the book during a good flag's formation looks nearly identical to a bad one's (pole delta 0.519 / 0.520, flag delta
0.486 / 0.483, cancel 0.478 / 0.474); the only visible gaps are absorption (0.37 / 0.29) and imbalance drift (+0.01 / −0.08).
Conclusion, together with the 11-06 at-break study: the NQ order book around these flags does not separate winners from
losers at any point of the formation at this sample size (~115/period — a small effect is not ruled out, a usable one is not
there). FLAG_ABSORB is a hypothesis for its own test if the founder wants one; nothing here gates anything.
