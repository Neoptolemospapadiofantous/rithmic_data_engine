# 2026-11-03 — pasted 100 hypotheses, lane 1: opening range (H1–H20)

Founder: "add to do and test these as well" (a pasted list of 100 NQ intraday hypotheses; five lanes, this file = 1–20).
Written BEFORE any run. Read-only research; edge_lab only (`build-exp/edge_lab`, 3 threads, nice 10), no rebuilds.

Data: NQ 1m cache (`data/edge_lab/cache`, 2010-07 → 2026-10-16). Every new spec runs `to: 2024-12-31`; 2025-01 → 2026-10 stays
sealed and is looked at once, only for a spec that PASSES all gates.

## Common base for the new specs ("the plain ORB")
Range = RTH high/low of the first m minutes (`rhi(m)`, `rlo(m)`, NaN until the range is complete — no look-ahead).
Entry = the first 1-minute CLOSE beyond the range (scan tf 1, 09:35 → 12:00), filled at the next bar's open, one trade a day,
first side wins (this is also H20's "two-sided, first fill wins"). Stop = the opposite side of the range (floor 0.05 ATR).
Target 1R. Flat 15:55. Direction D = (close > rhi) − (close < rlo).
Filter specs use m ∈ {5, 15, 30} (3 variants — the walk-forward picks one each month).

## Triage

| # | hypothesis | status | source / new id |
|---|---|---|---|
| 1 | 5-min ORB, opposite-side stop, 1R | ALREADY TESTED | `bdh_orb5` (grid incl. stop = opposite side, rr 1; FAIL SCREEN, best −2.08 WF), `orb5` srng=1 (FAIL CONTROLS), `orbx5_base` (FAIL WF) |
| 2 | 15-min range, same | TESTABLE (exact 1R + range stop not run on all days; `orb15` used rr ≥ 1.5, `hw_orbx15_gap_rr1_s1` gap side only) | `h100_02_orb15_1r` (1 variant) |
| 3 | 30-min range, same | TESTABLE | `h100_03_orb30_1r` (1 variant) |
| 4 | 60-min range, same | TESTABLE (ib_break used a 5m close + mid / 0.25 ATR stop) | `h100_04_orb60_1r` (1 variant) |
| 5 | long only above 200-day SMA, short only below | TESTABLE on the plain ORB (the trend filter was run only on the gap-side ORB: `rg_orbx15_gap_trend` PASS / `_not` PASS — i.e. it did not separate) | `h100_05_orb_sma200`: base + D·(px − sma200) > 0 |
| 6 | skip when range > 0.5 % of price | TESTABLE (width was tested in ATR units only: orb5/orb15 w, `rg_orbx15_gap_narrow/wide`, orb_regime narrow OR) | `h100_06_orb_rng_lt05pct`: (rhi − rlo) ≤ 0.005·open |
| 7 | skip when range < 0.1 % of price | TESTABLE (same) | `h100_07_orb_rng_gt01pct`: (rhi − rlo) ≥ 0.001·open |
| 8 | break → retest of the boundary within 20 bars → holds → enter | TESTABLE (all retest tests carried a direction source: `gap_or_retest` PASS, `dir_or_retest`/`wk_or_retest` CONTROLS, `bdh_orb_retest` SCREEN; the break-sets-direction version is not in the ledger) | `h100_08_orb_retest20`: a high above rhi(m) (low below rlo) first within the last 21 bars, the other side unbroken, the last bar's low touches rhi (high touches rlo) and it closes back beyond → enter the break's side |
| 9 | only when VWAP slope agrees | TESTABLE (`orbx*_vwap` used price vs VWAP, not the slope) | `h100_09_orb_vwapslope`: D·(vwap − lag(5, vwap)) > 0 |
| 10 | breakout bar must CLOSE outside (no wick triggers) | ALREADY TESTED | close-based `orb5`/`orb15`/`orbx*_base` (FAIL CONTROLS / WF) vs touch-based `orb` (FAIL CONTROLS); the new base is close-based too |
| 11 | cumulative delta over the opening range agrees | ALREADY TESTED (2023-03+ only) | `orb5_rangeflow` / `orb15_rangeflow` (dwin of the range window; FAIL CONTROLS), `orb5_of`/`orb15_of` (RTH cdelta; FAIL CONTROLS) |
| 12 | fade a failed first break that closes back inside within 5 bars | ALREADY TESTED | `ps_orb_failfade` (NOT READY, screen), `pr_fbo_orb` (NOT READY), `orb5_sweep_price` / `orb15_sweep_price` (FAIL SCREEN), `ib_fade`, `all_range` (FAIL SCREEN), orb_regime REVERSE (negative on every regime) |
| 13 | target 50 % of range, stop = full range | TESTABLE on all days (`hw_orbx15_gap_rr05_s1` = gap side, FAIL SCREEN) | `h100_13_orb_half`: stop = rhi − rlo, target 0.5R |
| 14 | target = measured move (range height projected from the break level) | TESTABLE for 5/15/30 (the 60-min one is `ps_ib_mm`, RESEARCH-READY gap side) | `h100_14_orb_mm`: stop opposite side, target = break level ± range height (expressed in R) |
| 15 | pre-market 09:00–09:30 range, first break after 09:30 | TESTABLE (not in the ledger; `ps_on_accept` used the whole overnight range) | `h100_15_pm_orb`: whi/wlo(9,0,9,30), 1 variant |
| 16 | only when the 09:25–09:30 move > 0.1 % in the break's direction | TESTABLE | `h100_16_orb_pre5`: D·(open − at(9,25)) > 0.001·open |
| 17 | only in the gap's direction | ALREADY TESTED | `orbx5_gap` / `orbx15_gap` PASS (WF +6.49 / +6.84), `bdh_orb15_gap` CONTROLS, `gor_*`/`gap_or_retest` PASS |
| 18 | only against the gap | TESTABLE (only the mixed complement `orbx*_gap_not` ran: no-gap + against-gap days, FAIL SCREEN) | `h100_18_orb_vsgap`: |gap| ≥ 0.1 ATR, !rollwin, D = −sign(gap) |
| 19 | IB (first hour) extension, target = IB height | ALREADY TESTED | `ps_ib_mm` ext 1 (RESEARCH-READY, gap side), `ib_break` PASS, `ib_narrow` PASS, `ib_fade` FAIL |
| 20 | two-sided ORB, first fill wins | ALREADY TESTED | it is the default shape of every ORB spec (max_trades 1, either side): `orb` (touch = stop-order version, FAIL CONTROLS), `orb5`, `orb15` |

No hypothesis in this lane is DESCRIPTIVE. NEEDS DATA: none — H11 is answered only on 2023-03+ (aggressor data).

## Pass rule
The unchanged edge_lab gates (screen ≥ 100 trades net > 0 at 1.0 pt; walk-forward ≥ 30 OOS, net > 0, PF ≥ 1.05; controls
≥ 95 % vs random direction AND vs random time or day; robustness ≥ 5/7 incl. 2023–26 positive; prop break-even fee > $150).
Extra reads (not gates): any PASS must also be positive at the live cost 1.5 pt (= WF net − 0.5); flag anything that only
survives at 1.0. A PASS that is the known gap-side ORB in disguise (e.g. H5/H16 days are mostly gap days) is noted as such.
Holdout 2025-01 → 2026-10: looked at once, only for a full PASS.

13 new specs (H2, H3, H4, H15 one variant each; nine filter specs × 3), 31 variants in total.

## Result
Run 2026-11-03 ~13:20 ET as written (`build-exp/edge_lab`, `--threads 3`, data 2010-07 → 2024-12; reports
`data/edge_lab/reports/h100_*.md`, loaded into `research_ideas`). WF = walk-forward net pts/trade at 1.0 pt; live cost 1.5 pt = WF − 0.5.

| # | id | verdict | screen (all days, best variant) | WF pts/trade (OOS n) | trades/yr | note |
|---|---|---|---|---|---|---|
| 2 | h100_02_orb15_1r | FAIL SCREEN | −1.03 | −2.08 (732) | 44 | random time beats it 98 % of seeds |
| 3 | h100_03_orb30_1r | FAIL SCREEN | −0.26 | +6.35 (798) | 48 | WF positive only because a single variant stands aside after a losing year (no trades 2010-18); all-days net < 0 |
| 4 | h100_04_orb60_1r | FAIL CONTROLS | +0.55 | +3.39 (799) | 48 | random time 46 % — the day's move, not the break; 2010-18 −6.6 |
| 5 | h100_05_orb_sma200 | FAIL WF | +0.05 | +0.25 (657) | 40 | trend side adds nothing on the plain ORB |
| 6 | h100_06_orb_rng_lt05pct | FAIL SCREEN | −0.24 | +1.36 (668) | 41 | |
| 7 | h100_07_orb_rng_gt01pct | FAIL SCREEN | −0.26 | +1.95 (1,009) | 61 | |
| 8 | h100_08_orb_retest20 | FAIL SCREEN | −0.31 | −1.34 (781) | 47 | without a direction source (gap) the retest loses; random time/day 0 % |
| 9 | h100_09_orb_vwapslope | FAIL SCREEN | −0.26 | +1.99 (950) | 58 | |
| 13 | h100_13_orb_half | FAIL SCREEN | −1.37 | −3.28 (496) | 30 | high-win-rate shape loses to cost (as `hw_orbx15_gap_rr05_s1`) |
| 14 | h100_14_orb_mm | FAIL SCREEN | −0.52 | −1.03 (904) | 55 | |
| 15 | h100_15_pm_orb | FAIL SCREEN | −0.69 | −2.44 (591) | 36 | pre-market range is no better than the RTH range |
| 16 | h100_16_orb_pre5 | **PASS (all 5 gates)** | +7.88 (m=30, t 1.60 vs 2.39 needed for best-of-3) | +11.68 (225), PF 1.43, t 2.07 | 14 | see below — holdout FAILS |
| 18 | h100_18_orb_vsgap | FAIL SCREEN | −0.59 | +1.53 (582) | 35 | against-the-gap ORB = nothing (gap-side is the PASS, H17) |

**H16 in detail.** Passes every gate at 1.0 pt and survives 1.5 pt (+11.2) and cost × 1.5, controls 100 / 97 / 100 %, prop
break-even fee $1,398. But: 14 trades/yr; 2010-18 negative (−2.10/trade, n 71; 2011-14 all losing years), the screen t (1.60) is
under the best-of-3 luck bar; it is one PASS among 31 variants / 13 specs in this lane. Not the gap ORB in disguise — split
post hoc (scratchpad, not loaded): gap-agree days +4.24 WF (79), other days +7.20 (120), both FAIL CONTROLS alone.
**Sealed holdout 2025-01 → 2026-10-16, looked at once:** m=30 (the in-sample best) −10.47 pts/trade (33 trades), m=15 +7.20 (39),
m=5 −13.84 (46); 1 of 3 variants positive. **Holdout fails → H16 is NOT research-ready**; nothing from this lane goes to readiness.

Lane verdict: the plain ORB in every pasted shape (5/15/30/60, touch or close, 1R / 0.5R / measured move, retest, fade,
pre-market range, width in % of price, 200-day side, VWAP slope, against the gap) has no edge on NQ 2010-24. The only ORB forms
that pass remain the already-known gap-side ones (H17: `orbx5_gap`/`orbx15_gap`, `gap_or_retest`, `gor_or5/30`) and the IB break
(H19: `ib_break`, `ib_narrow`, `ps_ib_mm`).
