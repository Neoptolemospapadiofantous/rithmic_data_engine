# 2026-11-03 — VWAP + volume-profile levels: probability of bounce vs break by level × time × context, trade only the best cells

Written BEFORE the run. Founder: "vwap and volume profile should work, based on time and probability on the levels" (+ chart with OPOC,
OVAL, PD POC, PD VAL). Earlier level tests used one fixed rule per level (fade or break); this maps the probability per cell and trades
only cells whose PAST probability beats the cost (walk-forward). Program `research/programs/level_probability_map.py`.

## Levels (15 types, all known before the touch)
Session VWAP and VWAP ± 1 SD / ± 2 SD (from the previous 1m bar); prior RTH day POC / VAH / VAL / high / low; OVERNIGHT session
(18:00 → 09:29) POC / VAH / VAL / high / low. Profiles: 1m closes × volume, bins 0.05 % of price, value area 70 % grown from the POC.

## Events
A TOUCH = a 1m bar (09:35-15:00 ET) whose range contains the level while the previous close was on one side ("from above" = testing it as
support). At most one event per level per 30-minute bucket (the first). Entry at the next bar's open in the BOUNCE direction (away from
the level, back the way price came) — the BREAK direction is the exact mirror. Symmetric barrier ± k × ATR (k ∈ {0.10, 0.20}; ATR = 14-session
mean RTH range), stop first when one bar covers both, else exit at the 60th bar's close. One position at a time, ≤ 3 trades a day.

## Cells and selection
Cell = level type (15) × time bucket (09:35-10:00, 10-11, 11-12, 12-14, 14-15) × approach side (2) × day context (trend: |price − 09:30 open|
≥ 0.5 ATR at the touch, else balance) = 300 cells, each with a bounce side and a break side. Each year Y from 2016 trades a cell side only if,
on years 2011 … Y−1, it netted > +1 pt per trade at today's size after cost with t ≥ 2 and n ≥ 60.

## Cost — both views
REAL (judged): 1.36 pts per MNQ round trip at that day's price + 0.5 on stops, shown at today's size ((gross − cost) × 307 / ATR).
v2 shown: gross × 307 / ATR − cost.

## Bar (fixed now)
2 reads (k 0.10, 0.20). PASS if the walk-forward trades 2016-26 have: PF ≥ 1.3, t ≥ 3, positive in 2016-20, 2021-24 and 2025-26,
random-direction control ≥ 95 % (400 draws), shuffled-cell control ≥ 95 % (selection re-run with cell labels shuffled within each year,
20 draws), ≥ 30 trades a year. Also printed: the probability table (bounce rate per cell, n) for the founder, and PF / drawdown at 1 MNQ.

## Results (appended after the run)
Run 2026-11-03 ~09:00 ET as written. Output `research/programs/out/level_probability_map.txt`. 99,838 level touches 2010-26
(89,154 in 2011-24), 15 level types incl. the overnight POC / VAH / VAL / high / low.

**FAIL — no cell qualifies, at either barrier.** Across all touches the bounce rate is **50.0 %** (± 0.1 ATR) and **50.1 %** (± 0.2 ATR):
a level touch, on average, is a coin flip. The most one-sided of the 300 cells sit at 41-59 % on ~200-700 touches each (e.g. "VWAP+1,
11-12, from above, trend day: bounce 58-59 %, n 201"; "PD POC, 11-12, from below, balance: bounce 42-43 %"; "ON VAL, 11-12, from above,
balance: bounce 55-56 %, n 508"). With 300 cells and n ≈ 200-500 each, chance alone spreads cells to about 42-58 % (± 2.5 SE), so these are
exactly what noise looks like — and no cell netted > +1 pt per trade with t ≥ 2 on the years before any test year, so the walk-forward never
took a trade. The overnight profile levels (the founder's OPOC / OVAL) behave like the rest: 55-56 % at best in one time bucket.
Matches the ledger: price is neither attracted to nor repelled by VWAP / profile levels beyond chance; as signals they do not work; whether they help as places to SET
stops and targets for the opening trades was NOT tested here.
