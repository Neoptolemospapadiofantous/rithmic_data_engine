# Pre-registration — test A: a smarter ENTRY for the 10:00 path × direction pair (written 2026-11-02, BEFORE any run)

Founder item "test A": enter the 10:00 pair smarter using the order book, to cut its entry cost.

## Background (2026-11-02 fill audit, scratch audit_cost/)
The pair (`path_dir`, pd_source both, pd_at 1000, eff ≥ 0.55, stop 0.25 ATR, 1R) is the main edge. On 37 months of NQ MBO
a market entry on the 10:00 minute costs +0.4 pt vs the bar open at 0 ms, +2.0-2.8 at 250 ms, +3.6-3.9 at 1 s (the
signal predicts the opening rush). A resting limit at the signal price fills 73-75 % in 60 s and misses the winners
(−3.9 pts/signal vs market). Live orders leave 0.16-0.3 s after the bar close and fill ~0.2 s later.

## Signal set (fixed)
The edge_lab `pair_1r` trades (audit_cost/pair/reports/pair_1r.trades.csv) dated inside the MBO archive
(2023-03 → 2026-03, NQ.c.0 MBO, read-only). Direction, stop (0.25 × day ATR) and 1R target from the spec. Stops and
targets are anchored at each variant's own FILL price (as a live bracket is), exits use the audit's REAL model
(stop-market fills at the touch after the trigger; target is a queue-tracked limit), flat 15:55 ET.

## Baseline and references
- **B0** market, arrives 10:00:00.250 (live-like). THE BASELINE.
- **M0** market, arrives 10:00:00.000 with the 10:00 decision known (oracle — the ceiling for (a)).

## Variants (15)
(a) PRE-ARMED: decide at τ from the same formula (gap side, rollwin, ATR from the edge_lab cache; bars 09:14-09:58 from the
cache; the 09:59 bar partial and px = last MBO trade at τ). A wrong early "no" falls back to B0; a wrong early "yes"
is flattened at market at 10:00:00.250 (round trip paid); a wrong side is flattened and B0 taken on the right side.
- A1 τ 09:59:50, arrive 10:00:00.000 · A2 τ 09:59:55, 0 ms · A3 τ 09:59:58, 0 ms
- A4 τ 09:59:58, arrive 09:59:59.950 (just before) · A5 τ 09:59:58, arrive 10:00:00.050 (realistic wire)
- A6 = A3 but a wrong early "yes" is KEPT to its own exits (not flattened)

(b) FIRST PULLBACK in the rush (decision at +250 ms as today): a limit at (best trade price in the signal direction
since 10:00:00) − k ticks, re-pegged as the extreme moves (queue position reset on every re-peg; a limit at or through
the far touch takes it), market fallback at +250 ms + N.
- B1 k1 N2s · B2 k1 N5s · B3 k2 N2s · B4 k2 N5s · B5 k3 N2s · B6 k3 N5s

(c) IMBALANCE-TIMED: L1 imbalance I = (bid qty − ask qty)/(bid qty + ask qty), signed with the trade; from +250 ms;
market order arrives 100 ms after the trigger (needs a direct book feed); fallback market at +250 ms + N.
- C1 I ≥ +0.5, N 5 s · C2 flip: I ≤ −0.3 then ≥ +0.3, N 5 s · C3 = C2 with N 15 s

## Measures
Per variant: fill timing, net pts per SIGNAL (commission 0.91 pt per round trip, incl. extra round trips of (a)),
difference vs B0 in points and in ATR units × 307 (today's ATR), by year 2023 / 2024 / 2025-26, and paired t of the
per-signal difference vs B0. Early-decision accuracy over EVERY ok day in the window (agree / false yes / false no /
wrong side) for τ 50/55/58 s. 25K effect: the best variant's mean per-trade change (ATR-scaled) added to the engine's
`path_dir` eval trades in the passers.py machinery, compared with the current-plan baseline.

## Pass bar (fixed now)
A variant is worth engineering if its per-signal gain vs B0 is ≥ +1.0 pt at today's ATR, paired t ≥ 2, and positive in
each of 2023, 2024 and 2025-26. No re-tuning after the run; at most these 15 variants + 2 references.
