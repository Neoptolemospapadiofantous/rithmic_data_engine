# Does the CPI day set the direction for the next days? (pre-registered 2026-11-10)

Founder: "we don't want to trade on the day. but shouldn't that even set the direction for the next days?"
Program: research/programs/cpi_next_days.py → out/cpi_next_days.txt. Written BEFORE the run; never edited after (dated addenda only).

## Data
NQ and ES 1-minute bars (data/edge_lab/cache, NY wall-clock epochs), 2010-07 → 2026-11. CPI days = config/skip_days/cpi.txt
(BLS release dates, 08:30 ET). RTH = 09:30-15:59; daily close = the 15:59 bar close.

## Signal (known at the CPI day's close)
S = sign of the CPI day's move, measured two ways (both reported, A is primary):
- A: CPI-day RTH close − prior day RTH close (includes the 08:30 reaction).
- B: CPI-day RTH close − CPI-day 09:30 open (the session after the release only).
Also the size bucket |move| / ATR14 (≥ 0.5 ATR = "big").

## Outcome
Signed return in the direction of S from the CPI-day close to the close of day +1, +2, +3, +5 (trading days), in points and in ATR,
minus the $5/contract cost once (NQ 0.25 pt, ES 0.10 pt) — i.e. "buy (sell) the CPI close, hold N days".

## Controls
1. Every NON-CPI day with the same rule (does any day's move continue?), same N.
2. Same CPI days with the signal sign shuffled (2,000 permutations) → p.
CPI must beat control 1 (difference CPI − all-days, day-block bootstrap CI).

## PASS (all)
For the primary signal A and at least one N: mean signed return > 0 and > control 1 in 2010-18 AND 2019-26 (same N),
permutation p < 0.05 on 2010-26, and ES the same sign. With 2 signals × 4 horizons × 2 size buckets = 16 cells, ~1 would
show p < 0.05 by chance; a lone pass is noted as likely chance. A pass is a candidate for a forward test, not a trade.
