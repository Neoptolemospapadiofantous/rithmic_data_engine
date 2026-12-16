# Volume-profile nodes as first-touch entries on ES, RTY, ZN and HG (pre-registered 2026-12-15, before any run)

Founder 2026-12-15: "what about volume profile, volume nodes on multiple instruments — check to see if we have a positive PF".

## On record already (not repeated)
NQ, the same trade: `2026-12-14_vp_node_touches.md` — FAIL 0 of 12 (fade and through at POC / VAH / VAL / HVN / LVN / overnight POC, none
beat cost in all three periods, none beat a placebo level in both). Older profile tests on NQ are listed there.
NEW here: the identical levels and the identical trade on four other markets, with profit factor reported per cell.

## Data (1-minute bars, ET wall-clock epochs)
ES  `edge_lab_live/cache/ES.csv` (2010-07 →) · RTY `rty_1m` RTY.c.0 (2017-07 →) · ZN `zn_1m` ZN.c.0 (2010-06 →) · HG `hg_1m` HG.v.0 (2020-01 →),
all under `/media/theone/381C48C51C48803C/databento_20261110/`. Raw files are UTC and are converted to ET wall-clock epochs.
GC is left out: `gc_1m` is GC.c.0, the calendar front month, 252 k bars in 16 years — not the traded contract.
Session = 09:30–15:59 ET, kept when it starts at 09:30 and has ≥ 300 bars. For RTY / ZN / HG a session is skipped when its contract
(instrument_id) differs from the prior session's (roll: yesterday's levels are on another contract). ES has no id column — same handling as NQ.

## Levels and trade — exactly `vp_node_touches.py`
Yesterday's 09:30–15:59 profile in bins of max(one tick, 0.02 × ATR14): POC, VAH, VAL (70 %), HVN, LVN (same definitions), overnight POC
(18:00 → 09:29), and a PLACEBO level = yesterday's close + u × ATR14 (seed 20261215, ≥ 0.05 ATR14 from every real level).
First touch 09:30 → 15:00 by a bar whose previous close was on the other side by ≥ 0.05 ATR14, filled when the bar trades through the
level by one tick. FADE = against the approach, THROUGH = with it. Stop 0.20 ATR14, target 0.40 ATR14, both in one bar = stop, flat 15:55.
One trade per level per day. ATR14 = mean RTH range of the prior 14 sessions.
Cost = $5 per contract round trip: ES 0.10 pt, RTY 0.10 pt, ZN 0.005 pt, HG 0.0002. R = (points − cost) / stop distance.
Ticks: ES 0.25, RTY 0.10, ZN 1/64, HG 0.0005. On ZN and HG $5 is under one tick, so a second PF column adds one tick of slippage.

## Cells: 4 markets × 6 levels × FADE / THROUGH = 48 judged; the placebo both ways per market as the reference
Periods P1 2011-18, P2 2019-24, P3 2025-26. A period counts for a cell when it has ≥ 60 trades (P3: ≥ 15).
PASS: P3 and at least one earlier period count; mean R > 0 in every counted period; profit factor (all years, on R) > 1; pre-2025 pooled
t ≥ 3.1 (about 0.001 one-sided, 48 cells); mean R above the placebo's (same market, same trade) in every counted pre-2025 period.
Reported besides: PF per cell at $5 and at $5 + one tick; how many cells have PF > 1 against how many placebo cells do.
Program verdict: PASS when at least one cell passes. A pass is a candidate for a forward record, never a rule change.

Program research/programs/vp_nodes_multi.py → out/vp_nodes_multi.txt. One run.
