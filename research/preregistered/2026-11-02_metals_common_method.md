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
