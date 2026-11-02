# Pre-registration — pasted setups: REVERSALS and RANGE DAYS, NQ (written 2026-11-02, BEFORE any run)

Founder pasted a list of setups to test (NQ only). This group: liquidity sweep / stop run, failed breakout, double top/bottom
with lower-high / higher-low confirmation, climactic wide-range bar then inside bar, VWAP rejection (trend day / balanced
day), range fades, mean reversion to VWAP / range midpoint, avoiding 11:30-13:30 and waiting for the afternoon expansion.

## Step 1 — already tested (not repeated)

Sweep/stop-run reclaim fades (sw_conf_* 11 ids today, *box_sweep_* 14 ids, reversal plan R2/R3), plain double bottom/top
(pat_double, pat_double_casc, reversal_double.cpp D1-D3), VWAP-band / no-direction / quiet-day VWAP fades (hw_fade_band_*,
nd_vwap, rd_vwap, highvix_vwap_fade, blindspot quiet MR + scale-in), first-hour range poke fades on realised range days
(rd_range, ib_fade, range_day_fade), lunch moves (cal_lunch_*, lunch_*, rv_lunch), morning-range break after 13:00 on
quiet mornings (quiet_pm_break), first VWAP pullback with the day (gap_vwap_pb, dir_vwap_pb, ema9_vwap_first_*). Their v2
verdicts are read from data/readiness/all/scorecard.csv and the sweepconf scratch scorecard; all NOT READY.

## Step 2 — what is new here (34 variants, 9 ids, sealed at 2024-12-31)

All NQ 1-min bars, next-bar-open entry (edge_lab), flat 15:55, one trade a day, ES as the second market. Specs
research/ideas/pr_*.json.

| id | rule | grid | n |
|---|---|---|---|
| pr_dbl_hl | 5m: a pool of equal lows (eqlo 12 bars, 0.08 ATR) seen 10 min ago after a ≥ d·ATR drop into it; the two bars since both hold ≥ 0.03 ATR above it (higher low) and the last bar closes above the high of the 6 bars before it → long; mirror for tops. Stop 0.05 ATR beyond the pool. 10:00-15:00 | d {0.3, 0.6} × rr {1, 2} | 4 |
| pr_climax_ib | a wide-range bar (range ≥ 2.5 × its 20-bar ATR) that made the RTH extreme, then an inside bar; the first 1-min close beyond the inside bar AGAINST the climax → fade, stop 0.02 ATR beyond the climax bar. 10:00-15:00 | tf {5, 15} × rr {1, 2} | 4 |
| pr_fbo_orb | 5m close beyond the 15-min opening range that holds only 1-2 closes, then a close back inside → trade to the OTHER side of the range (or 1R); stop beyond the break's extreme (or ≥ 0.15 ATR). 09:55-14:00 | tg {other side, 1R} × sm {wick, ≥0.15 ATR} | 4 |
| pr_fbo_lvl | the same failed break (held ≤ 2 closes) of yesterday's high/low or the overnight high/low. 09:45-14:00 | rr {1, 2} × sm | 4 |
| pr_vwrej_trend | trend day = RTH VWAP moved ≥ s·ATR in 60 min; a 5m bar touches VWAP and closes back on the trend side, the 4 last closes never accepted the other side and another touch (≤ 0.05 ATR) happened in bars 3-6 (repeated rejection) → WITH the trend. Stop 0.03 ATR beyond the touch (≥ 0.08 ATR). 10:35-14:30 | s {0.15, 0.3} × rr {1.5, hold} | 4 |
| pr_vwbounce_bal | balanced day: overnight range < 0.55 ATR, VWAP flat (< 0.08 ATR in 60 min), RTH range so far < 0.6 ATR; a 5m bar that touches VWAP and closes back in the top (bottom) 40 % of its range on the side it came from → away from VWAP. 10:35-14:30 | tg {1R, day extreme} | 2 |
| pr_qib_fade | quiet day forecast at 09:30 (overnight range < 0.55 ATR, \|gap\| < 0.3 ATR): 5m poke beyond the first-hour range that closes back inside → fade, stop beyond the poke. 10:35-15:00 | tg {IB middle, IB opposite side} × sm {wick, ≥0.15 ATR} | 4 |
| pr_pm_expand | afternoon expansion: first 5m close beyond the 11:30-13:30 range → with it. 13:35-15:00 | sm {range middle, 0.25 ATR} × rr {2, hold} | 4 |
| pr_mid_expand | comparison: the same break of the 10:30-11:30 range taken at midday. 11:35-13:30 | same | 4 |

(pr_pm_expand vs pr_mid_expand answers "wait for the afternoon expansion instead of a midday entry".)

## Pass bar

docs/readiness_standard.md v2: RESEARCH-READY = no FAIL in R1-R9 (screen, walk-forward n ≥ 150 / PF ≥ 1.15 / ≥ +0.08 R,
controls, stability, cost stress ×2, ES, robustness, sealed 2025-26 holdout not t < −1, t ≥ 3.0). Any RESEARCH-READY id goes
through the 25K account test (eval 4 / funded 2, alone; on the plan's off days; as the funded strategy) against the funded
gap retest 0.75R baseline (median first payout 1.6 mo, 83 % ≤ 3 mo, $2,419-2,655/yr). No re-tuning after the run.

## Result

2026-11-02, run once (full history incl. the sealed holdout), scored with readiness v2. **NOTHING PASSES — all 9 NOT
READY, so no 25K account test.** Walk-forward 2011-24 (trades/yr · win % · net pts/trade at today's ATR and cost · PF · t ·
years + · holdout 2025-26 n / R):

| id | /yr | WR | net | PF | t | yrs + | holdout | first fails |
|---|---|---|---|---|---|---|---|---|
| pr_dbl_hl | 127 | 47 % | +0.7 | 1.05 | 0.8 | 8/14 | 152, +0.11 R | R2 R3 R4 R5 R6 R9 |
| pr_climax_ib | 13 | 42 % | −5.2 | 0.94 | −0.4 | 6/13 | 3, −1.03 R | R1 … R9 |
| pr_fbo_orb | 63 | 44 % | −1.1 | 1.02 | 0.2 | 7/11 | 43, −0.29 R (t −2.0) | R1 … R9 |
| pr_fbo_lvl | 65 | 47 % | +0.2 | 1.05 | 0.6 | 5/10 | 175, −0.04 R | R2-R7, R9 |
| pr_vwrej_trend | 6 | 30 % | +13.3 | 1.62 | 1.4 | 6/12 | 16, −0.12 R | R1 R2 R3 R4 R9 (n 80) |
| pr_vwbounce_bal | 10 | 41 % | −6.9 | 0.71 | −1.9 | 3/9 | 3 | R1 … R7, R9 |
| pr_qib_fade | 23 | 38 % | −2.1 | 0.98 | −0.2 | 6/11 | 19, −0.40 R (t −2.0) | R1 … R9 |
| pr_pm_expand | 67 | 46 % | −3.3 | 0.95 | −0.6 | 4/12 | 31, −0.22 R | R1-R5, R7-R9 |
| pr_mid_expand | 126 | 42 % | +1.9 | 1.11 | 1.8 | 10/13 | 222, −0.04 R | R2 R3 R5 R7 R9 |

Notes: the afternoon expansion is NOT better than the midday entry (pm −3.3 vs mid +1.9 pts/trade; both fail) — the
"avoid 11:30-13:30, wait for 13:30" rule has no support here. Fading on quiet-forecast days loses again (quiet IB fade, balanced
VWAP bounce). VWAP rejection with the trend is the only positive shape but fires 6×/yr (80 trades) and fails controls and
strength. Scratch: /tmp/claude-1000/-home-theone-Desktop-rithmic-engine/3d7e1788-4e69-4881-b60d-10a32b74765f/scratchpad/paste_reversal/
(scorecard.md, out/reports/).
