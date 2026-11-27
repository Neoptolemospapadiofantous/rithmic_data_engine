# Conditioned time-of-day grid — 2026-11-03

Pre-registration research/preregistered/2026-11-03_tod_conditioned.md · program research/programs/tod_conditioned.py. Days 3884 (20110103–20261016); block A days with a defined gap 3338. Points at today's size (× 307 / ATR_d); main cost 1.36 pts per MNQ RT; v2 view 1.97 (4.43 at 10:00). Cells with ≥ 100 trades 2011-24: **M = 8910** → Bonferroni bar t ≥ **4.39** (one-sided 5 %).

## State sizes (days 2011-24 / 2025-26)

- A gap up · VIX up · weak: 344 / 23
- A gap up · VIX up · not weak: 417 / 41
- A gap up · VIX dn · weak: 116 / 7
- A gap up · VIX dn · not weak: 851 / 83
- A gap dn · VIX up · weak: 234 / 25
- A gap dn · VIX up · not weak: 376 / 39
- A gap dn · VIX dn · weak: 95 / 5
- A gap dn · VIX dn · not weak: 633 / 49
- B VIX up · weak: 688 / 58
- B VIX up · not weak: 924 / 90
- B VIX dn · weak: 238 / 15
- B VIX dn · not weak: 1716 / 155

## Cells over the luck bar (t ≥ 4.39, 2011-24, main cost): 0


**NEW evidence (bar + beats its own unconditional cell by > 2 SE + 2025-26 > 0): 0**

By block/side over the bar: 

## Top 15 by t regardless of the bar

| blk | state | entry→exit | side | n 11-24 | pts/trade | t | v2 cost pts (t) | uncond. same cell pts (t) | diff z | 2025-26 n pts (t) |
|---|---|---|---|---|---|---|---|---|---|---|
| B | VIX up · weak | 18:30→16:30 | long | 604 | +44.96 | 4.02 | +44.35 (3.97) | +16.68 (3.51) | +2.33 | 55 +81.41 (1.74) |
| B | VIX up · weak | 18:00→03:30 | long | 676 | +15.22 | 3.92 | +14.61 (3.76) | +5.60 (3.47) | +2.29 | 57 +1.57 (0.08) |
| B | VIX up · weak | 18:00→09:00 | long | 677 | +21.66 | 3.91 | +21.05 (3.80) | +8.86 (4.00) | +2.14 | 57 +14.01 (0.57) |
| B | VIX up · weak | 18:30→13:00 | long | 619 | +36.18 | 3.88 | +35.56 (3.81) | +13.72 (3.48) | +2.22 | 55 +21.08 (0.55) |
| B | VIX up · weak | 19:00→16:30 | long | 597 | +43.02 | 3.87 | +42.40 (3.82) | +16.09 (3.44) | +2.23 | 55 +79.97 (1.72) |
| B | VIX up · weak | 19:00→13:00 | long | 615 | +35.36 | 3.83 | +34.75 (3.76) | +13.16 (3.41) | +2.22 | 55 +19.64 (0.52) |
| B | VIX up · weak | 18:00→13:00 | long | 662 | +34.68 | 3.80 | +34.06 (3.74) | +13.89 (3.68) | +2.11 | 55 +11.96 (0.31) |
| B | VIX up · weak | 18:00→16:30 | long | 642 | +41.62 | 3.80 | +41.00 (3.74) | +17.16 (3.78) | +2.06 | 55 +72.29 (1.61) |
| B | VIX up · weak | 18:30→15:30 | long | 616 | +40.24 | 3.79 | +39.63 (3.74) | +14.78 (3.27) | +2.21 | 55 +79.22 (1.84) |
| B | VIX up · weak | 18:00→03:00 | long | 676 | +14.16 | 3.79 | +13.55 (3.62) | +5.40 (3.53) | +2.17 | 57 -8.92 (-0.48) |
| B | VIX up · weak | 18:30→16:00 | long | 616 | +40.95 | 3.73 | +40.34 (3.67) | +14.14 (3.04) | +2.25 | 55 +72.46 (1.59) |
| B | VIX up · weak | 23:00→03:00 | long | 635 | +8.58 | 3.71 | +7.97 (3.44) | +3.39 (3.72) | +2.09 | 56 -10.13 (-1.14) |
| B | VIX up · weak | 19:00→16:00 | long | 612 | +40.54 | 3.71 | +39.93 (3.65) | +13.58 (2.98) | +2.28 | 55 +71.02 (1.57) |
| B | VIX up · weak | 18:30→12:00 | long | 624 | +32.42 | 3.70 | +31.81 (3.63) | +12.87 (3.49) | +2.06 | 56 +16.99 (0.46) |
| B | VIX up · weak | 02:00→03:00 | long | 671 | +5.31 | 3.69 | +4.70 (3.26) | +0.33 (0.58) | +3.22 | 57 -7.78 (-1.29) |

## Best cell per state — chosen on 2011-19, judged 2020-24, holdout 2025-26 (main cost)

| blk | state | chosen cell | side | 2011-19 pts (t) | 2020-24 pts (t) | 2025-26 pts (t) | same cell uncond. 2020-24 / 2025-26 |
|---|---|---|---|---|---|---|---|
| A | gap up · VIX up · weak | 10:00→16:30 | long | +52.88 (3.47) | +9.28 (0.53) | +44.36 (1.13) | +5.22 / +0.03 |
| A | gap up · VIX up · not weak | 09:30→10:30 | short | +10.53 (1.45) | +8.71 (0.84) | -13.01 (-0.62) | -3.12 / -3.84 |
| A | gap up · VIX dn · weak | 09:30→10:00 | long | +24.81 (2.18) | -9.03 (-0.86) | -20.94 (-0.62) | +1.84 / -4.58 |
| A | gap up · VIX dn · not weak | 11:00→14:00 | long | +9.04 (2.19) | +1.46 (0.24) | -15.49 (-1.09) | +7.14 / +0.76 |
| A | gap dn · VIX up · weak | 09:30→10:30 | long | +13.25 (1.17) | +1.50 (0.11) | -2.60 (-0.06) | +0.40 / +1.12 |
| A | gap dn · VIX up · not weak | 16:00→16:30 | long | +6.09 (1.84) | +4.03 (0.86) | -3.98 (-0.74) | +0.16 / -0.40 |
| A | gap dn · VIX dn · not weak | 09:30→10:00 | long | +6.94 (1.62) | +4.66 (0.85) | +2.20 (0.16) | +1.84 / -4.58 |
| B | VIX up · weak | 02:00→03:00 | long | +7.10 (3.95) | +2.64 (1.11) | -7.78 (-1.29) | -0.86 / -0.74 |
| B | VIX up · not weak | 22:30→02:30 | long | +6.51 (2.91) | -2.79 (-0.80) | -4.65 (-0.75) | +1.25 / -0.38 |
| B | VIX dn · weak | 07:30→08:30 | long | +10.54 (2.98) | -14.12 (-3.67) | +6.63 (0.44) | -2.85 / +0.39 |
| B | VIX dn · not weak | 23:30→11:30 | long | +19.38 (3.51) | -0.77 (-0.11) | -7.62 (-0.57) | +2.98 / -4.22 |

Chosen cells positive out of sample: 2020-24 7/11, 2025-26 3/11 (gap dn · VIX dn · weak has < 100 days 2011-24 and no eligible cell).

Informational: block A alone (RTH entries, 1470 cells, bar 3.98): 0 cells over it.
