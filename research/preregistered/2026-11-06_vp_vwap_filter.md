# 2026-11-06 — Prior value area + VWAP as a filter on OUR strategies' trades (written before the run)

Founder: "the thing is to know if we can identify anything with this information with our strategies. Possibly add a POC VAL VAH with
a vwap for example". Read-only; research/programs/vp_vwap_filter.py.
Already closed (not repeated): the profile as an entry trigger (va_break, 80 % rule, auction setups), VWAP SD bands at POC / VAH / VAL
as entries (2026-11-03_vwap_sd_vp.md), prior-day / overnight levels as a flag confluence (2026-11-04_flag_confluence_context.md K4 / K5).
New: the profile + VWAP as a FILTER on the trades our books already take.

## Data
Trades: PAIR, CASCADE, WEAK, GOR (walk-forward files of the account model, as in 2026-11-06_session_study.md; R = net ÷ stop, WEAK's unit
0.2 × ATR) and FLAGS (arm D, out/flag_tf_series/tf_12345.csv). Entry price = the close of the 1-minute bar of the entry minute (the leg
files carry no entry price) — for FLAGS the file's own entry. Prior value area / POC = the previous full RTH session's profile from
1-minute bars (vp_session.py method; the exact-data check 2026-11-06 found VAL / VAH within 4 ticks of exact at the median). VWAP =
session VWAP from 09:30 to the bar before the entry minute (typical price × volume).

## The filter (one per trade, known at entry)
WITH VALUE = price beyond the prior value area on the trade's side (long: above VAH; short: below VAL) AND on the trade's side of VWAP.
## Decision (per strategy)
WITH VALUE vs the rest, R per trade. PASS: diff ≥ +0.15 R in BOTH 2019-22 and 2023-26, and permutation p ≤ 0.01 on 2019-26 (the
WITH-VALUE label shuffled among the same year's trades, 5,000; Bonferroni over 5 strategies). [Amended before the run: the first draft
swapped in another session's profile, which puts the value area at the wrong PRICE level — not a valid control.] Also reported, not
decisive: INSIDE VALUE (entry between VAL and VAH) and AGAINST VALUE (beyond the value area on the other side), and VWAP alone.
A pass → a paper variant with the filter; nothing changes in a running book.

## Results
(appended after the run)
Fix after the first run (no verdict changed by it): WEAK enters at 09:30 — no bar before the entry, so every WEAK trade was dropped
(n 0). At 09:30 the price IS the VWAP: the VWAP part is treated as neutral (satisfied) and WEAK is judged on the value-area part alone.
Run 2026-11-06 (research/programs/vp_vwap_filter.py → out/vp_vwap_filter.txt). **All five FAIL** (one-sided p 0.29-0.98; 2019-26 diff
PAIR −0.01, CASCADE −0.01, WEAK −0.79 (wrong way), GOR +0.03, FLAGS −0.26).
Why the VWAP half adds nothing: our books already trade on the VWAP side — FLAGS and GOR 100 % of trades, CASCADE 98-99 % (13-16 trades
a period against VWAP; those few are bad: −0.95 / −0.21 / −0.51 R), PAIR 85-98 %. The value-area half: FLAGS and GOR are already beyond
prior value on their side ~80-90 % of the time (the gap rule puts them there). Descriptive, not acted on: WEAK (the weak-day long, entry
at the open) did best opening INSIDE prior value in 2019-22 / 2023-26 (+0.73 / +1.07 R vs +0.01 / −0.56 opening above VAH) but the
other way round in 2010-18 — inconsistent; not a filter.
