# The order book and aggressors at the small-box break (pre-registered 2026-11-20, before the run)

Founder: "is there anything we should be expecting on the book for the breakout" → (overview's open items) "go for all".
Already closed: 49 inside-candle order-flow features on flags (2026-10-24), book imbalance as a trigger (loses) / inverted gate (hint),
order flow on big bars, aggressor flow on ORB. Never tested: the book at a box break. Every number below is ours.

Program research/programs/small_box_book.py → out/small_box_book.txt. Read-only. Hole-filled NQ 1-minute cache (column 7 = aggressor
buy volume) + NQ.book.csv (per minute: qimb = top-of-book size imbalance, + = bid heavier). Order-by-order days only:
2023-03-01 → 2026-03-18. Boxes S / M, CONTEXT, bracket, cost $5, entry window, one position at a time: as 2026-11-20_small_boxes.md.
Population = the break taken WITH THE DAY. Periods: 2023-24 and 2025-26.

## Reads (known at the close of the break bar; s = trade side)
- B1 BOOK ON OUR SIDE: mean qimb × s over the box's last 5 minutes > 0 (complement: ≤ 0 = the book leans against the break).
- B2 AGGRESSORS ON OUR SIDE IN THE BOX: share of the box's aggressor volume on the trade's side > 0.50.
- B3 AGGRESSIVE BREAK BAR: share of the break bar's aggressor volume on the trade's side ≥ 0.60.

## Pass (3 reads × 2 sizes = 6 looks, ≈ 0.2 false PASS by chance; either direction counts, so 12 one-sided looks ≈ 0.3)
The read (or its complement) is > 0 in 2023-24 AND 2025-26, above the other side in BOTH periods, Welch t ≥ 2 between the two sides
over the whole span, ≥ 20 trades a year on the winning side. With ~450-570 trades per size only a large effect can pass; a PASS is a
candidate for a forward record on the live top-of-book feed, not a rule. No other reads or cut-offs after this run.

## Results
### Run 2026-11-20 (out/small_box_book.txt)
**0 of 6 reads pass** (578 S and 460 M breaks with the day, 2023-03 → 2026-03). Net R 2023-24 / 2025-26:
B1 book on our side: S +0.143 / +0.000 vs other side +0.015 / +0.013 (t +0.80) · M +0.080 / +0.097 vs +0.062 / +0.043 (t +0.35).
B2 aggressors on our side in the box: S +0.004 / −0.041 vs +0.134 / +0.016 (t −1.15, the wrong way) · M +0.051 / +0.105 vs −0.000 / −0.064 (t +0.99).
B3 aggressive break bar: S −0.002 vs +0.007 overall · M +0.063 vs +0.076 — no difference.
Nothing reaches t 1.2; signs disagree between the two box sizes. No book or aggressor read to expect at the break. Closed.
