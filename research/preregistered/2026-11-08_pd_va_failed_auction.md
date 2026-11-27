# 2026-11-08 — Prior-day value area: failed auction back inside → mean reversion to PD POC (written before the run)

Founder: "test another strategy with PD VAL / PD POC / PD VAH, volume profile, mean reversion". Already dead in the ledger (not re-run):
the 80 % rule from an OPEN outside value (2026-11-01 va_80, ~42 % far-edge rate, FAIL), touch-bounce at PD POC/VAH/VAL (2026-11-03 level
map, 50.0 % bounce), VWAP 2-3 SD fades with profile confluence (2026-11-03, negative after cost). NEW here: an INTRADAY excursion outside
prior value that FAILS (a 5m close back inside), traded back toward the PD POC with the stop beyond the failed extreme. Hint that motivates
it: 2026-11-01 va_break — the 5m close beyond value lost to random direction in 0 % of seeds ("fading it would have won").
Program research/programs/pd_va_failed_auction.py, read-only. NQ decides 2010-07 → 2026-11-05; ES confirms.

## Profile
Prior FULL RTH session (≥ 350 bars) profile exactly as vp_behaviour_scan.py: 1m bar volume spread over its high-low ticks, POC = busiest
tick, value area 70 % grown from the POC. ATR = edge_lab ATR (14 prior full RTH ranges).

## Rule (per RTH session, 5m bars built from 1m, 09:30 start)
SHORT: a 5m high ≥ PD VAH + e × ATR (the excursion), later a 5m CLOSE ≤ PD VAH (back inside), at or before 14:30 → enter at the next 1m
open. Stop = highest high since the excursion began + 1 tick (minimum 0.05 ATR from entry). LONG mirror at PD VAL. Skip if the entry is
already at/through the target. One trade per side per day, one position at a time, flat 15:55. Stop first when a 1m bar covers both.
Cells: e ∈ {0.05, 0.15} × target ∈ {PD POC, far edge of the value area} = 4 → Bonferroni p ≤ 0.0125. Reported, not judged: fixed 1R target.

## Cost
Real points at that day's price: NQ 1.36 per round trip + 0.5 on stops (ES 0.5 + 0.25). R = net pts ÷ stop distance. Points also shown at
today's size: net × 479 / ATR (cost charged BEFORE scaling).

## Control — does the level matter?
Same rule with a FAKE value area: the real VAL/POC/VAH shifted by +0.5 and −0.5 × the value-area width (same widths, same days, same
code). Paired per day: real minus fake net R per session, within-year permutation of the sign, p ≤ 0.0125.

## Bar (fixed now)
A cell PASSES if: net R/trade > 0 in 2010-18, 2019-22 AND 2023-26; pooled t ≥ 3; PF ≥ 1.2; ≥ 20 trades/year; beats the fake-level control
(p ≤ 0.0125); ES same rule net R > 0 over 2019-26. A pass = a paper variant only; nothing changes in any book.

## Results
(appended after the run)

## Addendum, before any result was seen (founder: "for london and asia")
The same rule, cells, cost, control and bar run separately on ASIA (18:00-01:59 ET) and LONDON (02:00-09:29 ET), with the levels from the
prior completed RTH session (the same PD POC / VAH / VAL). Signals until 60 min before the session ends; flat at its last minute.
Each session is its own family of 4 cells (Bonferroni p ≤ 0.0125 within it); a pass in one session is not pooled with another.

### Run 2026-11-08 (research/programs/pd_va_failed_auction.py → out/pd_va_failed_auction{,_asia,_london}.txt). **All 12 cells FAIL.**
Net R/trade by cell (e 0.05 POC / 0.05 far / 0.15 POC / 0.15 far), NQ:
- NY 09:30-14:30: −0.091 / −0.098 / −0.047 / −0.037 (t −5.2 … −1.8, PF 0.77-0.91, 114-165/yr); 2023-26 alone +0.006 / −0.001 / +0.029 /
  +0.034. Real vs fake levels +0.009 … +0.019 R per session, p 0.05-0.32 — the only session where the real levels lean better, not enough.
- LONDON: −0.198 / −0.181 / −0.097 / −0.101 (PF 0.65-0.75); real − fake −0.007 … −0.016 (p 0.76-0.90).
- ASIA: −0.183 / −0.171 / −0.105 / −0.075 (PF 0.63-0.78); real − fake −0.001 … −0.008 (p 0.58-0.85).
ES the same in every session (ES Asia 0.15/far 2019-26 +0.005 is the only non-negative). Win rates 37-64 %: the trade back to the POC
often works, but the losers (back out past the failed extreme) plus cost outweigh it. Overnight, the prior day's value levels behave like
random levels (fake-level control equal or better). Not adopted.
