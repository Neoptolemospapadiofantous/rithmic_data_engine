# Zarattini-Aziz-Barbon "Noise Area" intraday momentum, as published, on NQ and ES (pre-registered 2026-11-11)

Founder: "what else is left. check online". Source: "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)"
(Swiss Finance Institute RP 24-97, version 2025-02-03; SPY 2007-2024, Sharpe 1.33 with volatility sizing, 1.24 at fixed size, hit 43 %).
The ledger tested the same authors' 5-minute ORB (orb5_zar, FAIL) but never this strategy ("noise area" appears nowhere in it).
Program: research/programs/noise_area_momentum.py → out/noise_area_momentum.txt. Written BEFORE any run; never edited after.

## Rules (the paper's, unchanged)
Data: hole-filled 1-minute NQ and ES bars (cache_filled), RTH 09:30-15:59 ET, sessions with ≥ 350 bars.
- move(d, m) = |close of minute m / the 09:30 open of day d − 1|. sigma(d, m) = mean of move over the 14 sessions before d.
- Upper(d, m) = max(open_d, previous session's last RTH close) × (1 + sigma(d, m)); Lower = min(open_d, previous close) × (1 − sigma).
- VWAP = RTH volume-weighted average of (high + low + close) / 3 up to minute m.
- Decisions only at HH:00 and HH:30 from 10:00 to 15:30, on the close of the minute that ends there. Flat: go long if close > Upper,
  short if close < Lower. Long: close the position if close < max(Upper, VWAP) (and go short if close < Lower); short mirrored.
  Everything flat at the 15:59 close.
- Size: 1 contract, fixed (the paper's fixed-size version). Cost $5 per position opened (NQ 0.25 pt, ES 0.10 pt), in bp of the entry.
Also shown, no PASS: the stop checked every minute instead of every half hour.

## Judged on
Net bp per position and per session; periods 2010-19, 2020-26, 2025-26; NQ primary, ES confirmation.
Control (other-day twins, the ledger's rule for same-day look-ahead): each position's side, entry minute and exit minute applied to 5
random OTHER sessions of the same calendar year, 200 runs; the strategy must beat the twins, otherwise it is "being in the market at
those hours".
Second control: "follow the move since the open at 10:00, hold to 15:59" on every session — the cheapest form of the same bet.

## PASS
NQ: net per session > 0 in all three periods; t of daily net ≥ 3 over 2010-26; above the twins' 95th percentile in 2010-19 AND 2020-26;
and above the 10:00 follow-the-open control's net per session in both. ES: net per session > 0 over 2010-26.
If it passes: it is one more form of the morning-direction bet, to be compared with the cascade on shared days before any use.
