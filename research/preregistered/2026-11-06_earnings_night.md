# 2026-11-06 — Mega-cap earnings nights: does the after-hours move continue or reverse? (written before the run)

Founder: "we want to find that edge no one has. what can we do" → "go for it". Forced / informed flow with exact timestamps: SEC EDGAR
8-K item 2.02 acceptance times (research/programs/inputs_earnings/megacap_earnings_edgar.txt, 7 mega-caps; replication on
nq_large15_earnings_edgar.txt, 15 more). Read-only; research/programs/earnings_night.py. NQ (and ES) 1-minute bars, ET wall clock,
2010-07 → 2026-11-05; ATR = edge_lab ATR (inputs_20261106). Cost 1.36 pts per round trip, real points.

## Events
EARNINGS NIGHT = a trading day D with at least one filing accepted 16:00-16:59 ET on D (multiple filings the same night = one event).
AH = (NQ close of the 16:59 bar − the 15:59 close) ÷ ATR  (the after-hours reaction, 16:00-17:00).
Then: ON = 18:00 reopen → 09:29 close next session; NEXT = 09:30 open → 15:55 next session (both ÷ ATR, and in points).
CONTROL NIGHTS = days with NO filing from either list and |AH| in the same range — is it earnings, or any after-hours move?

## Tests (each two-sided; 2 tests × 2 horizons → Bonferroni p ≤ 0.0125)
E1 OVERNIGHT: trade at the 18:00 reopen in the direction of AH when |AH| ≥ 0.10 ATR, exit 09:29. Net points per trade (after cost)
   signed (+ = continuation pays). PASS: same sign in 2010-18, 2019-22 and 2023-26, pooled |t| ≥ 2.5, and differs from the CONTROL nights'
   same trade with permutation p ≤ 0.0125 (labels shuffled between earnings and control nights within year).
E2 NEXT SESSION: the same, entry 09:30 open, exit 15:55 — continuation (with AH) or reversal (against AH) decided by the sign.
Replication: the 15-company list's nights (with no mega-cap filing) must show the same sign in 2019-26.
Descriptive: AH size distribution, correlation of AH with ON and NEXT, by ticker; ES the same.

## Results
(appended after the run)
Run 2026-11-06 (research/programs/earnings_night.py → out/earnings_night.txt). NQ: 319 mega-cap earnings nights, 530 15-list-only,
2,480 control nights. **Both FAIL.**
- The reaction is immediate: |AH| (16:00-17:00) median 0.21 ATR on earnings nights vs 0.06 on control nights (p90 0.70 vs 0.17).
- After it, nothing stable: corr(AH, overnight) +0.10 / −0.20 / +0.10 and corr(AH, next session) −0.01 / −0.16 / −0.09 by era.
- E1 overnight with the AH move (|AH| ≥ 0.10 ATR): −0.1 / −23.4 / +8.6 pts per trade (t −0.64), vs control −5.4; earnings − control
  +1.3 pts, p 0.87; the 15-list −58 pts (2019-26) — no continuation and no reversal.
- E2 next session with the AH move: −3.0 / +3.7 / −67.8 pts (t −1.48), earnings − control −14.8, p 0.13; 15-list +2.0 — the 2023-26
  reversal (n 49) does not appear in the other eras or the replication list.
ES: the same picture (E1 −2.7 pts t −1.71, E2 −2.2 t −0.88). The market prices the report inside the after-hours hour; the overnight
and the next session do not trade on it in a repeatable direction.
