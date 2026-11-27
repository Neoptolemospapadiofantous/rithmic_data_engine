# 2026-11-03 — Cut the cost, not the signal: NQ minis at ≥ 10 micros, and limit entries

Written BEFORE any run. Founder: "test all"; this item: several near-miss setups are real before cost but smaller than cost —
can the COST be cut instead of the signal tuned? Two levers, each tested on bars that are already fixed (no new bar invented).
Programs (new files, originals untouched): `research/programs/cost_rescore.py`, `vwap_sd_vp_cost.py`, `auction_theory_cost.py`,
`limit_entry.py`; outputs in `research/programs/out/`.

## (a) Full-contract cost (applies ONLY at ≥ 10 micros of size)

At ≥ 10 MNQ the same exposure can be held as 1 NQ (10 MNQ = 1 NQ in $/pt). Only the COMMISSION part of the cost changes.
- Measured: Tradeify MNQ $1.82 per contract round trip (config/tradeify_config.json `_commission_note`) = 0.91 pt per MNQ.
- NQ commission is NOT measured (same note). Assumption range, stated as such: **$3.50 – $5.00 per NQ round trip** →
  0.175 – 0.25 pt per NQ-equivalent point (÷ $20/pt). Scenarios: `MNQ` 0.91 (today's model), `NQ_hi` 0.25, `NQ_lo` 0.175.
- Spread/impact 0.45 pt, the latency term k × ATR (k 0.010 for 10:00 entries, 0.002 otherwise) and +0.5 pt on stop exits are
  KEPT unchanged (the 0.45 was measured on NQ MBO, so it is not an MNQ-only cost; keeping it is conservative).
- So per MNQ-equivalent round trip the saving is 0.66 – 0.735 pt; nothing else moves.
- ES (vwap_sd_vp only): today MES 0.5 pt + 0.25 on stops. Assumed ES mini: 0.25 pt + 0.25 on stops (commission $4-5 / $50 pt
  ≈ 0.09 + half the 1-tick spread 0.125 + slack). Labelled an assumption.

Re-scored, same pre-registered bars, cost the ONLY change:
1. **Readiness scorecard** (data/readiness/all, 862 NQ setups): `cost_rescore.py` re-implements readiness.cpp v2's R2, R4, R5,
   R8, R9 from each setup's wf_trades file. It must reproduce the stored scorecard (wf_pf, wf_exp_r, t, stress_pf, gates) at
   the MNQ cost before any re-score is believed (match ≥ 99 % of setups on every gate, else stop and report). R1, R3, R6, R7,
   R10-R12 are edge_lab / build / forward outputs and are held as stored (R1 and R7 were measured at edge_lab's 1.0 pt — a
   lower cost can only help them, so holding them is conservative). R5 stays "PF ≥ 1.05 at TWICE the modelled cost" — twice
   the NQ cost. Report: every setup whose R1-R9 level moves from NOT READY to RESEARCH-READY, and the "cost-only near-misses"
   (setups whose only R1-R9 FAILs are among R2/R4/R5/R8/R9) with their gate rows under each scenario.
2. **vwap_sd_vp** (bar in preregistered/2026-11-03_vwap_sd_vp.md): NQ cost 1.36 → 0.70 (NQ_hi) / 0.625 (NQ_lo) per RT + 0.5 on
   stops; ES 0.5 → 0.25 + 0.25 on stops. Same walk-forward choice, same PASS bar (t ≥ 3, PF ≥ 1.2, three periods > 0, random
   direction ≥ 95 %, ≥ 20 trades/yr, ES confirmation > 0). Also the one consistent cell (k3 fade near PD POC/VAH/VAL) net.
3. **auction_theory** (bar in preregistered/2026-11-03_auction_theory.md): COST 1.36 → 0.70 / 0.625, STOPX 0.5 unchanged;
   same 15 reads, same CANDIDATE bar (t ≥ 3, PF ≥ 1.2, 2011-18 and 2019-24 > 0, holdout > 0, control ≥ 95 %, ≥ 10/yr).

A FAIL → PASS flip counts only if it happens on the bar above, at BOTH NQ_hi and NQ_lo (the hi end is the one to trust).
Whatever flips is valid ONLY at ≥ 10 micros (1 NQ); at the 25K plan's 2-4 MNQ the MNQ cost stands.

## (b) Limit entries instead of market entries

Data: data/edge_lab/cache/NQ.csv (1m OHLCV, ET wall clock as UTC epoch). Trades: the walk-forward trade files of the plan legs
(data/readiness/all/reports/{pdm_mom, pdm_gap, gap_or_retest, hw_gap_or_retest_rr075_s1}__full.wf_trades.csv and
data/readiness/reports/so_cascade__full.wf_trades.csv). edge_lab enters at the open of the bar at `entry_epoch`.

- Limit at the market entry price improved by d = 1 or 2 ticks (long: open − d; short: open + d), placed at that bar's open.
- FILLED only if, within W = 1 / 2 / 5 minutes (bars entry … entry+W−1), price trades THROUGH the limit by ≥ 1 tick
  (long: low ≤ limit − 0.25; short: high ≥ limit + 0.25). A fill on a bar AFTER the trade's exit bar, or on the exit bar of a
  winning trade, counts as MISSED (the move left without us). Unfilled = no trade, 0 pts, no cost.
- Filled trade = the same trade (same exit price and time), gross + d.
- Scored at today's size like readiness v2: gross × 307 / day ATR − today's MNQ cost (0.91 + 0.45 + k × 307 + 0.5 on stops).
  Two cost views for a filled limit: (i) SAME cost as market (only the d improvement), (ii) entry half of spread/impact
  (0.225) and the latency term removed (a resting order pays neither) — (ii) is the optimistic bound.
- Report per leg × d × W: fill rate, mean gross (today size) of filled vs missed signals (adverse selection), net pts per
  SIGNAL (missed = 0) vs market, and the same for 2023-26 alone (today's price regime; a 1-tick through-trade at ATR 30 in
  2011 is a much bigger relative move, so old-era fill rates understate today's).
- Verdict per leg: limit BETTER only if net per signal beats market in both 2011-22 and 2023-26 under cost view (i).
  1-minute bars cannot show queue position: a touch-plus-one-tick fill is the standard conservative proxy, not a proof —
  any "better" result needs a paper/MBO queue check before it changes how an order is sent.

## Results (appended after the run)
Run 2026-11-03 ~11:50 ET as written. Outputs: `research/programs/out/{cost_rescore.txt, vwap_sd_vp_cost.txt, auction_theory_cost.txt,
limit_entry.txt, limit_entry.csv}`. Both copied programs reproduce their originals exactly in the MNQ scenario; `cost_rescore.py`
reproduced the stored scorecard on all 862 setups (0 gate mismatches) before re-scoring.

**(a) NQ minis instead of ≥ 10 micros — a small, real but mostly unusable gain.** Commission 0.91 → 0.25 / 0.175 pt per MNQ-eq
(NQ fee ASSUMED $5.00 / $3.50 per RT — still unmeasured) lifts every setup by ~+0.007 R and ~+0.2 t; nothing turns over.
- Scorecard: research-ready 149 → 155 (NQ_hi) / 157 (NQ_lo), none lost. Flips at BOTH ends (the ones the bar counts):
  `hw_gap_or_retest_rr075_s1` (R2: +0.080 → +0.086 R, t 2.85 → 3.08), `gor_or5` (R8 holdout turns positive), `cascade_t0955`
  (R2 exp crosses 0.08), and three that only climb from R9 FAIL into the 2.5-2.65 WARN band (`cascade_vvix_high_compl`,
  `rg_gap_or_retest_fri_not`, `vx_orbx15_gap_skewhi_not`). All six sit exactly on a threshold — with 862 ideas tried that is
  the gate edge moving, not new evidence. R2/R4/R5/R8/R9 passes: +18/+28/+57/+16/+24 setups.
- **The catch: lower cost exists only at ≥ 10 micros, and at that size none of the six fits any account** — their 95 % one-year
  drawdown is $2.6-4.5k PER MICRO (×10 = $26-45k), against a $2,000 (50K) / $4,500 (150K) allowance. For the 25K plan
  (2-4 MNQ) the MNQ cost stands and nothing changes.
- Plan legs at NQ cost: pdm_mom t 2.34 → 2.46 (still R9 FAIL), pdm_gap / gap_or_retest / so_cascade unchanged levels (PF +0.016-0.02).
- vwap_sd_vp: FAIL unchanged — all 72 NQ cells still negative 2011-24 (best k3 fade-reject at PD POC/VAH/VAL 2R −0.14 R NQ /
  −0.15 R ES, was −0.27 / −0.32); walk-forward −0.010 R PF 0.98 (NQ_hi) / −0.057 R PF 0.91 (NQ_lo), ES confirm −0.17 to −0.22 R.
  The 0.5-pt stop slip, not commission, dominates a 1-SD stop.
- auction_theory: FAIL unchanged — composite 80 % N10 net +3.74 → +7.4 / +7.8 pts, PF 1.08 → 1.16 / 1.17, t 0.60 → 1.19 / 1.26
  (bar t ≥ 3, PF ≥ 1.2), 2019-24 still negative (−1.0 / −0.9). Direction control still 100 %; the move is just small.

**(b) Limit entries 1-2 ticks better — WORSE on every plan leg, every d × W, both eras, even the optimistic cost view.**
1-minute proxy (fill = trade-through by ≥ 1 tick). 2023-26 fill rates are high (82-97 %), but the signals that do NOT fill are the
ones that leave at once: missed signals average +21 to +68 pts (today size) vs +7 to +36 for filled ones, and the 1-2 tick saving
(0.25-0.5 pt, ~0.2 pt more with no entry spread/latency) cannot pay for them. Net per signal, 2023-26, 1 tick within 1 min,
market → limit(i): pdm_mom +32.9 → +25.2, pdm_gap +11.0 → +5.0, gap_or_retest +15.1 → +13.2, hw_gap_or_retest +7.3 → +4.6,
so_cascade +9.6 → +8.0 (2011-22 gaps larger: −3.6 to −9.2). Best case anywhere (gap_or_retest 1t W2, view ii) +15.25 vs +15.08
in 2023-26 but −4.8 in 2011-22. Verdict: keep MARKET entries; the opening signals are momentum — a resting order is filled
mostly on the trades that go wrong.

**Net:** cost cannot be cut enough to rescue a near-miss. NQ minis save ~0.7 pt per MNQ-eq but only at a size no account holds;
limit entries save ticks and lose the runners. The real remaining cost lever is the stop-exit slip (+0.5 pt, +3 ticks live).
