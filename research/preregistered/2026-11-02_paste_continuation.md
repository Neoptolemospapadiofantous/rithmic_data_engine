# 2026-11-02 — founder's pasted list: CONTINUATION patterns and CANDLE triggers at key levels

Written BEFORE the run. NQ only. Specs `research/ideas/pc_*.json` (`"to": "2024-12-31"`), run on copies with `.to` removed
(as `scripts/readiness.sh --all` does) and scored with `research/programs/readiness.cpp` under standard v2.

## Map — what the ledger already has (v2 verdicts from data/readiness/all/scorecard.csv, 2026-11-02)
- Break and retest of a key level: `gap_or_retest` (OR15 edge, gap side) RESEARCH-READY + its variants (gor_*, vwd_*, rg_*/vx_*);
  `dir_or_retest`, `wk_or_retest`, `bdh_orb_retest`, `smc_ob_retest` NOT READY. Prior-day / overnight H/L retests: only as
  break → box → go (`bb_pd*`, `bb_on*`, NOT READY) and break-through (`pdbox_/onbox_break_*`, NOT READY). → NOT covered: a
  pullback to a broken PD / ON high-low that holds.
- Flag after an impulse: `flag5_trend`, `fc5_*`, `fc3_*`, `hw_flag5_*` RESEARCH-READY; `fc2_*`, `flag1m_*`, `pat_flag*` NOT READY.
- Higher-low trailing: `bos_ema_*`, `pat_structure*`, `m1dir_bos_ema` (NOT READY). No swing-low stop + trailing exit tested.
- First VWAP pullback: `td_vwap_pb`, `trend_day_pb`, `gap_vwap_pb`, `dir_vwap_pb`, `wk_vwap_pb` NOT READY; `mom_scan_3_pb`
  RESEARCH-READY (momentum then VWAP touch). No "≥ x ATR away from VWAP, then first touch" test.
- Inside-bar breakout: `pat_inside`, `pat_inside_casc` (15m, no leg) NOT READY; `ib_break`/`ib_narrow` are the INITIAL BALANCE
  (not inside bars). No 5m/15m inside bar after a trending leg.
- Candles: `pat_engulf*`, `pat_pin*`, `pat_3bar*`, `pat_outside*` NOT READY — all without a key-level condition. Wide-range bar
  at its extreme: not tested as such.

## Rules (all: !rollwin, flat 15:55, decision on completed bars, px = next bar open; long rule shown, short mirrored)
1. `pc_pd_retest` — 5m bar trades back to ≤ ph + 0.05 ATR and closes above ph; the previous 5m bar closed above ph and the
   RTH high before the bar was ≥ ph + 0.1 ATR (it broke first); side: s=0 gap ≥ 0.1 ATR, s=1 px > VWAP. 09:40–14:00, 1/day,
   stop stopk·ATR, target 2R. Grid s ∈ {0,1} × stopk ∈ {0.25, 0.35} → 4.
2. `pc_on_retest` — same on the overnight high/low (onh/onl) → 4.
3. `pc_vwap_first` — px > open, RTH high before the bar ≥ VWAP + x ATR, then the first 5m bar that touches VWAP (± 0.05 ATR) and
   closes above it (max_trades 1 = first). 10:00–14:00. x ∈ {0.3, 0.5} × stopk ∈ {0.25, 0.35}, target 2R → 4.
4. `pc_ib5` — leg: cl(5,3) − cl(5,7) ≥ m ATR and the mother bar is up; bar 2 inside bar 3; bar 1 closes above bar 2's high;
   px > VWAP. Stop under the inside bar (+0.25, ≥ 0.05 ATR). 09:55–14:30, ≤ 2/day. m ∈ {0.15, 0.3} × rr ∈ {1.5, 2} → 4.
5. `pc_ib15` — same on 15m bars, leg over 3 bars, target 2R, 10:30–14:30. m ∈ {0.2, 0.35} → 2.
6. `pc_hl_trail` — a NEW confirmed swing low swl(5,n) that is above the one 60 min earlier, with swing high also higher (HH+HL),
   px > VWAP; stop at the swing low (+0.25, ≥ 0.05 ATR), no target, trail tr·R once +1R (structure-style exit). 10:00–14:30,
   ≤ 2/day. n ∈ {2,3} × tr ∈ {0.5, 1} → 4.
7. `pc_wrb_lvl` — 5m bar range ≥ w × its 20-bar ATR, closes in its top 15 %, and crosses (open ≤ L < close) ph, onh, VWAP,
   rhi(30) or a round 100. Stop half the bar (+0.25, ≥ 0.05 ATR). 10:00–14:30, ≤ 2/day. w ∈ {1.5, 2} × rr ∈ {1, 2} → 4.
8–10. `pc_engulf_lvl`, `pc_pin_lvl`, `pc_3bar_lvl` — the 5m candle (bullish engulfing / pin with ≥ 60 % lower wick closing in
   the top third / three-bar reversal) whose 2-bar low touched (≤ L + 0.03 ATR) and closed above a level L ∈ {ph, pl, pc, onh,
   onl, VWAP, rhi(30), rlo(30), round 100 below}; with the trend: tr=0 px > open and px > VWAP, tr=1 gap ≥ 0.1 ATR. Stop under
   the 2-bar low (+0.25, ≥ 0.05 ATR), target 1.5R, 09:45–14:30, ≤ 2/day. tr ∈ {0,1} → 2 each, 6.

**Total 32 variants** over 10 specs.

## Pass bar
Standard v2 (docs/readiness_standard.md) R1–R9 = RESEARCH-READY, today's measured cost per trade, holdout 2025-01 → fails only
on t < −1. A RESEARCH-READY result then goes through the 25K account test (alone eval 4 / funded 2; added to the plan's eval on
days it does not trade; as the funded strategy), compared with the funded gap retest 0.75R (median first payout 1.6 mo,
83 % ≤ 3 mo, $2,655/yr).

## Result (2026-11-02, 32 variants) — 0 of 10 RESEARCH-READY
Walk-forward 2011-24 at today's cost (ATR 307), v2 scorecard (R-units t, years +) · holdout 2025-26:
| spec | trades/yr | WR | net pts | PF | t | yrs + | holdout | first v2 fail |
|---|---|---|---|---|---|---|---|---|
| pc_pd_retest | 60 | 42 % | +0.4 | 1.06 | 0.67 | 7 | 102 tr, PF 1.28, +10.9 | R2 (t), controls marginal (dir 97.5 % < 99 %) |
| pc_on_retest | 58 | 42 % | −0.1 | 1.03 | 0.39 | 7 | 34 tr, PF 0.52 | R2, controls |
| pc_vwap_first | 48 | 41 % | +1.9 | 1.07 | 0.76 | 4 | 52 tr, PF 0.82 | R2, controls (time 55 %) |
| pc_ib5 | 18 | 35 % | −4.2 | 0.92 | −0.53 | 4 | 14 tr | R1 screen |
| pc_ib15 | 13 | 36 % | −11.0 | 0.81 | −1.18 | 2 | 33 tr | R2 |
| pc_hl_trail | 175 | 49 % | −1.0 | 1.02 | 0.32 | 5 | 80 tr, PF 0.54, t −2.2 | R2, holdout |
| pc_wrb_lvl | 119 | 41 % | −0.3 | 1.04 | 0.71 | 4 | 316 tr, PF 0.89 | R1 screen |
| pc_engulf_lvl | 83 | 40 % | −4.2 | 0.89 | −1.79 | 2 | 380 tr, PF 0.95 | R1 screen |
| pc_pin_lvl | 65 | 40 % | −0.3 | 1.06 | 0.73 | 3 | 322 tr, PF 0.79 | R1 screen |
| pc_3bar_lvl | 158 | 43 % | +1.0 | 1.09 | 1.65 | 8 | 440 tr, PF 1.06 | R2 (t < 3), controls 76 % |
Putting a candle AT a key level with the trend does not rescue the pattern_* family; break-and-retest works on the OR15 edge
(gap_or_retest) but not on the prior-day / overnight high-low. Reports + trades: session scratchpad paste_cont/out/reports/,
scorecard paste_cont/score/scorecard.csv.

25K account test of the EXISTING RESEARCH-READY setups of this group (paste_cont/cont25k.py, baseline plan eval + funded gap
retest 0.75R ×2 = median 1.6 mo, 83 % ≤ 3 mo, $2,655/yr): flag5_trend / fc5_* / fc3_early / hw_flag5_rr075 / mom_scan_3_pb /
gap_or_retest_eff alone 4/2: median 4.5 mo (mom_scan_3_pb, $1,730/yr) to > 12 mo; added to the plan's eval: 1.6 mo, $2,487–2,682
(no change); as the funded strategy: 3.5–9 mo, $216–1,919/yr (all worse); funded alongside the gap retest on its empty days:
best hw_flag5_trend_rr075_s2 1.5 mo / 78 % ≤ 3 mo / $2,712 and mom_scan_3_pb 2.2 mo / $2,944 — more $ but slower first payout.
