# 2026-11-02 — METALS lane: common method (written BEFORE any metals data was analysed; download had only started)

Gold and silver were never researched here (`grep -i 'gold|xau|silver|metal' research/README.md` → nothing).
Data: HistData free 1-minute bid bars XAUUSD / XAGUSD 2009 → 2026-10 (`research/programs/histdata_download.sh`).
Instruments traded: CME micro gold MGC ($10/pt, tick 0.1) and micro silver SIL (1,000 oz, $1,000 per $1, tick 0.005).
Spot ≈ futures intraday (basis is constant inside a day); P&L uses spot price changes × multiplier.

## Clock calibration (must pass before any idea is run)
Mean |1-min return| by NY minute-of-day, January vs July, on the file clock. NY-local-with-DST is CONFIRMED when the
08:20 COMEX open / 08:30 US-data spike sits at the same file minute in both months. If it moves one hour between seasons
the file is fixed EST and is converted. Results of ideas only count after this passes.

## Common rules (every idea)
- Trading day = 18:00 ET (prior day) → 17:00 ET. ATR = mean high−low of the 14 prior trading days with ≥ 80 % of expected minutes.
  Days with < 80 % of their minutes (holidays, holes) are skipped.
- One trade per day per variant. Signal on bars that closed by time T; entry at the open of the bar stamped T.
  Stop / target in ATR units fixed at entry; inside a minute the stop counts before the target. Flat at 16:45 ET (open of the 16:45 bar).
- **Cost per round trip per micro contract: MGC 2 ticks ($2.00) + $1.50 commission = $3.50; SIL 2 ticks ($10.00) + $1.50 = $11.50.**
- Walk-forward 2010-01 → 2024-12: each month trades the variant of the idea (per market) with the best net $ over the prior
  12 months; if that best is ≤ 0 the month stands aside. Every variant in every grid is counted.
- Controls on the walk-forward trades (300 seeds each): (a) random direction — same entries/exits rule, coin-flip side;
  (b) other-day random timing — the same variant, same entry time and same direction, on a random OTHER trading day of the
  same month. Clean = actual walk-forward net beats ≥ 95 % of seeds in both.
- Holdout 2025-01 → 2026-10 looked at ONCE per final candidate (walk-forward selection continued, no re-tuning).

## PASS bar (per idea per market)
walk-forward net > 0 AND (WR ≥ 55 % OR PF ≥ 1.4), ≥ 20 trades/yr, positive in ≥ 70 % of the years 2010–24 (≥ 11 of 15),
controls clean, holdout net > 0 with ≥ 30 trades. Also reported: daily P&L correlation with the NQ 10:00 pair trade
(pair_1r.wf_trades.csv), $ per micro per trade, $ per 1R.

## Results (run 2026-11-03 — lane verdict: ALL 7 IDEAS FAIL, 0 of 80 variants; holdout never opened)
Programs (repo): `research/programs/metals_{load,calib,build,ideas,wf,grid,reopen_check}.py`; outputs `research/programs/out/metals_*`
(walk-forward + controls `metals_wf_2010_24.txt`, every variant `metals_grid_2010_24.txt`, WF trades `metals_M*_trades_2010_24.csv`,
NQ pair input copied to `out/metals_input_pair_1r.wf_trades.csv`). Data stayed in the 2026-11-02 scratch (HistData, not re-downloaded).
- **Clock calibration PASSES** (`out/metals_calib.txt`): the 08:30 spike (4.7x/5.6x median gold, 4.0x/4.6x silver), 08:20 and 10:00 sit
  at the SAME file minute in Jan/Feb and Jul/Aug 2010-24, daily break 17:01-18:00 in both → the file is NY local with DST (despite
  HistData's "EST" label); bar stamp = bar start. No conversion applied.
- **Data hole**: HistData has no usable gold or silver minutes 2023-03 → 2023-07 (143 of ~260 good days in 2023). Those months trade
  nothing; the other-day control skips a trade whose month has no other good day (adds 0). 2009 silver is also thin.
- Readings chosen (conservative, documented): "holdout looked at once per final candidate" = opened only for an idea that passes every
  in-sample gate incl. controls — none did, so the 2025-01 → 2026-10 holdout was NOT looked at. "≥ 20 trades/yr" = WF trades / 15.
- Walk-forward 2010-24 (net $/micro after $3.50 MGC / $11.50 SIL): M1 gold path −$4,231 (PF 0.85, 4/15 yrs+); M2 silver path −$7,443
  (0.90, 3/15); M3 PM fix −$3,470 (0.91, 4/15); M4 AM fix −$784 (0.96, 5/15); M5 overnight-range break −$6,673 (0.82, 2/15); M6 overnight
  fade −$4,309 (0.89, 4/15); M7 gold–silver divergence −$1,439 on 63 trades (0.40, 4/yr — cannot reach 20/yr). No control p ≤ 0.05
  (best: M4 random-direction p 0.127). Correlation with the NQ pair trade ≈ 0 (−0.04 … +0.01 daily).
- Full grid, no selection: 5 of 80 variants net-positive 2010-24, all five M4 AM-fix FADE (best +$1,840 / 253 trades = +0.020R/trade);
  gross edges across the lane are ≈ 0 to +0.04R per trade against a cost of ≈ 0.05-0.08R. Not a cost problem with an edge underneath —
  there is no edge at these times.
- Reopen quality (audit note, `out/metals_reopen_check.txt`, diagnostic only): the 18:00 bar is missing 32 % (gold) / 35 % (silver) of
  days and its range is 2.35x the 03-08 baseline; 18:01-18:04 still 1.2x; the 18:00→18:30 part of the overnight move averages
  +0.017 ATR (gold) vs +0.028 for 18:00→08:20. Bid-only bars cannot show the spread, so any result anchored on the 18:00 open (M6) or
  the reopen high/low (M5's range) carries that risk — moot here, both fail.
