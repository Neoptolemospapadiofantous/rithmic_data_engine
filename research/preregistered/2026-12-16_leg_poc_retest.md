# Break of structure, then a retrace into the POC of the leg's own volume profile (pre-registered 2026-12-16, before any run)

Founder 2026-12-16: instagram.com/p/Dg_A5oRIE9I (jalen.trades, "Use Volume Profile with Market Structure for BEST Entries") → "run it now test".
His rule from the on-screen captions (audio not heard): lower high → lower low; fixed-range volume profile over that leg; sell the retrace
into its POC; stop above the lower high; target the lower lows. He gives no timeframe, swing rule or numbers — the ones below are ours.

## On record
BOS entries 09:35–11:30 (2026-10-18): all negative 2010–18. Order-block / FVG retests: no timing beyond the day's direction.
Prior-day profile nodes (2026-12-15): FAIL. NEW: the POC of the impulse leg itself as the retrace entry.

## Test (program leg_poc_retest.py; NQ trades with size, `databento_20261110/all_ticks/`, 09:30–12:00 ET, 2023-03 → 2026-03)
Bars built from the ticks at 1 minute and at 5 minutes. Pivot = a bar's high (low) beyond the 2 bars before and not exceeded by the 2 bars
after; known when the second bar after it closes. SHORT setup at the confirmation of a pivot low L that is below the previous pivot low,
when the last pivot high H between them is below the pivot high before it (lower high, then lower low). Longs are the mirror.
Leg = the ticks from the start of H's bar to the end of L's bar; profile in 1-point bins; POC = the centre of the bin with the most volume.
Entry: limit at the POC, filled when a print trades one tick through it, valid until a print one tick below L (new low → void) or 11:30.
Needs the POC at least one tick above the price at confirmation and a stop distance ≥ 2 points; leg ≥ 10 points.
Stop one tick above H, filled at the first print at or through it. Target (a) the leg low L, (b) 1 R; one tick through. Flat at the last
print before 12:00. Cost 0.25 pt. R = points ÷ (stop − entry). Every setup is scored alone (setups may overlap), so t is computed on DAILY sums.
Controls, same setups and code: MID = limit at the leg's midpoint · RANDOM = a uniform price in the middle 80 % of the leg (seed 20261216).

## Verdict — 4 cells (1m / 5m × target leg low / 1 R)
A POC cell PASSES when: mean R after cost > 0 in each of 2023-03→24-03, 24-04→25-03, 25-04→26-03 · ≥ 30 trades in each · daily t ≥ 3.0 ·
above BOTH controls' mean R in each period. VERDICT PASS if any cell passes. A pass is a candidate for a forward record, never a rule change.
Limits known before the run: 37 months, NY morning only, his discretionary reading of structure is not reproduced.
