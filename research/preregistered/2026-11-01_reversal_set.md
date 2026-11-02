# 2026-11-01 — Reversal set on NQ (the 2025-26 last-half-hour reversal, tested over all years, plus three siblings)
Written before the run. Motivation: 2026-10-31 found fading the 15:30→15:59 move earned +7.8 pts/day in 2025-26 (post hoc). Here the
reversal idea is tested as four fixed rules on 2010-07 → 2024-12 (edge_lab gates), then 2025-26 once, so the 2025-26 number is read next
to the full history rather than alone. NQ, cost 1 pt, confirm ES.
| id | rule |
|---|---|
| rv_close | at 15:30: fade the day's move (open→15:30) when |move| ≥ 0.5 ATR; stop 0.3 ATR, flat 15:59 |
| rv_stretch | 13:00–15:00, 5-min bar closes beyond VWAP ± 1.5 SD → fade toward VWAP; stop 0.25 ATR, target 1R, flat 15:55 |
| rv_lunch | at 12:00: fade the morning move (open→12:00) when |move| ≥ 0.7 ATR; stop 0.3 ATR, flat 15:55 |
| rv_pdx | 10:00–15:00, 5-min bar closes beyond the prior-day high/low by ≥ 0.1 ATR then the next closes back inside → fade; stop 0.25 ATR, 1R |
PASS = edge_lab PASS. Reported either way: 2010-18 / 2019-24 / 2025-26 pts per trade. If a rule fails 2010-24 but 2025-26 is strongly
positive, it is a REGIME HYPOTHESIS for forward paper, not an edge.

## Results — ALL FAIL at screen (2010-24): rv_close −0.05 pts/trade (291), rv_stretch −0.62 (210), rv_lunch −5.35 (145), rv_pdx +0.48 (133).
2025-26: rv_close +1.5 (101), rv_stretch −7.5, rv_lunch 2 trades, rv_pdx +0.6. The 2025-26 "fade the close" finding (+7.8/day on every
day) does NOT survive as a sized rule with a stop on big-move days (+1.5 on 101). No reversal rule qualifies even as a regime hypothesis.
