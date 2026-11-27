# 2026-11-05 — Ideas from the session behaviour map (written before the run)

Founder: "check all sessions … how they all behave" → "lets test ideas on the shape or how it moves". The map
(research/programs/session_behaviour.py → out/session_behaviour.txt, NQ 1m 2010-07 → 2026-10) showed: no session trends more than
another (efficiency 0.42-0.50 everywhere); every session mean-reverts slightly from 1 to 30 minutes (VR30 0.47-0.87); London's second
half reverses its first half in all three eras (−0.9 / −2.1 / −2.1 bps); Asia carries the overnight drift (+2.7 bps, t 4.2); NY faded
the overnight move in 2023-26 (−6.6 bps, t −1.8); cost is 0.03-0.06 of a 15-minute range in NY, 0.10-0.16 at night.

Fixed rules, no parameters chosen on the data (each one look; the threshold variants are named here):
- I1 LONDON FADE: at 05:30 ET take the opposite side of the 03:00→05:30 move, exit 08:00. I1b: only when that move ≥ 1 SD of the
  previous 60 days' 03:00→05:30 moves.
- I2 NY FADES THE OVERNIGHT: at 09:30 take the opposite side of the 18:00→09:30 move, exit 16:00 (positions legal: flat by 16:45).
- I3 ASIA 30-MIN FADE: in 20:00-03:00, after a 30-minute block whose move ≥ 1.5 SD of the previous 20 nights' Asia 30-min blocks,
  fade the next 30 minutes (one position at a time).
- I4 ASIA DRIFT LONG: buy 20:00, sell 03:00 every night. I4b: buy 18:00, sell 03:00.
Cost 1.86 pts per round trip (edge_lab 1.36 + 0.5). Results in bps of price, net; $ per MNQ at 28,000 (1 bp = 2.8 pts = $5.60).
Pass: net > 0 in all three eras (2010-17, 2018-22, 2023-26) AND t ≥ 2.0 on 2010-26 AND 2023-26 net > 0. A pass is a candidate for
edge_lab (walk-forward, controls, holdout) and, for I4, the prop simulation on END-OF-DAY drawdown plans (Lucid Pro / Tradeify
Select) — the 2026-11-03 overnight long failed on INTRADAY trailing, which those plans do not use. Not a trading change.
