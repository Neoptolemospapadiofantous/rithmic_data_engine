# Quant models round 3 — six remaining uses on our book (2026-11-10, founder: "test all")

All read-only, NQ 1m cache 2010-07 → 2026-11-05, $5 a contract (0.25 NQ pt, 0.10 ES pt). Information known before each decision only.
Periods 2010-14 / 2015-19 / 2020-26. Written before any result.

T1 Weak-day long (prior RTH IBS ≤ 0.3, prior VIX ≥ 20 → buy 09:30, sell 15:55). Filters known at the open: vol ratio tercile
   (yesterday RV ÷ its 250-day median), daily 2-state HMM (filtered, fit on earlier years), 2nd-order Markov of the last two daily signs,
   HAR forecast tercile (2015+). PASS: kept $/trade > all in every period AND removed trades ≤ 0 in ≥ 2 of 3 periods.
T2 NQ/ES pairs, Kalman hedge ratio. 5m RTH log prices, state = (α, β) random walk; δ and observation noise chosen on 2010-14 only.
   z = innovation / √(innovation variance). Enter the spread at |z| ≥ 2 (sell rich leg, buy cheap leg, ES qty = β·NQ notional / ES notional,
   fractional), exit at z crossing 0 or 15:55; one position at a time. Baseline: same with a 20-day rolling-OLS β. PASS: net > 0 in
   2015-19 AND 2020-26, t ≥ 3 on daily P&L 2015-26.
T3 Volatility sizing for prop survival. Book = flags 1 NQ + weak-day 2 MNQ + cascade 1 MNQ (ABK). Daily size w = clip(1/√ratio, 0.5, 1.5)
   vs flat at the same mean size. Eval from every 5th start day: +$3,000 target, $2,000 end-of-day trailing drawdown, day loss capped at
   −$1,000 (optimistic), 60 trading days max. PASS: blow-up rate lower AND pass rate not lower, in 2015-19 and 2020-26.
T4 Exits from the empirical hit-rate table. Cascade and flags re-simulated from bars with the trade's own stop; target multiple chosen per
   entry-hour bucket from {1, 1.5, 2, 3, 4 R, hold to 15:55} by the best mean on EARLIER years (walk-forward). Compared with the same
   simulator at the fixed live target (cascade 3R; flags vs their recorded arm-F result). PASS: walk-forward > fixed in 2015-19 AND 2020-26.
T5 HAR stops for flags. Same entries; stop distance = c·σ_HAR (σ of the session from the prior-close HAR forecast, c set so the median stop
   equals the median pole stop on earlier years) vs the pole stop; both exits = 2R target or 15:55, and both = 0.5R trail after +0.5R.
   PASS: HAR $/trade and $/R above the pole stop in 2015-19 AND 2020-26 under both exits.
T6 Daily strategy selection by regime. Legs A flags, K cascade, G gap retest, B ORB15, W weak-day (1 NQ each). Regime at the open = vol
   tercile or daily HMM state. In year Y a leg runs in a state only if its mean daily P&L in that state over years < Y is > 0.
   PASS: 2015-26 Sharpe AND max drawdown better than running all legs always, in both sub-periods.

## Results (run 2026-11-09 evening ET; out/quant_r3_daily.txt, quant_r3_pairs.txt, quant_r3_exits.txt) — all six FAIL
T1 weak-day: no state filter improves it; the removed trades are positive (Markov: removed +1,272 / +1,661 $/trade). High-vol days carry the leg
   (2020-26 high tercile +$1,179/trade vs low +$47), which the VIX ≥ 20 rule already captures.
T2 NQ/ES Kalman pairs: δ grid had to go down to 1e-12 … 1e-7 at 5m bars (textbook δ makes z ≈ 0). Chosen δ 1e-10, Ve 1e-5 on 2010-14 (+$2.9/day, t 0.8);
   2015-19 −$2.5/day, 2020-26 −$39/day net, negative even gross. Rolling-OLS baseline negative in every period.
T3 vol sizing (ABK eval): 2015-19 pass 45 % → 34 %, blow 12 % → 19 %; 2020-26 blow 53 % → 51 %. Worse.
T4 hit-table targets: cascade walk-forward 32 / 198 vs fixed 3R 38 / 219 $/trade; flags 48 / 124 vs recorded arm F 45 / 129. Fail.
   Side note (hindsight, not a pass): cascade with NO target (hold to 15:54) beat 3R in both periods (52 vs 38, 230 vs 219).
   The simulator reproduces arm F: stop + hold = 50 / 124 vs recorded 45 / 129.
T5 HAR stops for flags: worse with a 2R target (13.1 → 8.9, 17.9 → 13.1 $/trade), better with a 0.5R trail (10.5 → 11.8, 20.9 → 27.4).
   Fail by the both-exits rule; arm F does not use that trail.
T6 regime selection: Sharpe 1.65 → 1.49 (vol) / 1.64 (HMM) in 2015-19, 2.07 → 1.98 / 2.06 in 2020-26, same drawdown. Fail.
