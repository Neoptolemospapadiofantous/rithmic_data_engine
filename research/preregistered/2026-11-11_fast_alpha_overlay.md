# Concretum "fast alpha" execution overlay, as published, on NQ and ES (pre-registered 2026-11-11)

Founder: "test all" (online round 4). Source: Concretum QuanTips #2, "Improving Performance with Fast Alphas: A Tactical Overlay for
Intraday Trend Trading" (2026; SPY 5-minute 2007-2026; baseline Sharpe 0.87 → 0.99 with the overlay, net of IBKR commissions, no
slippage). Program: research/programs/fast_alpha_overlay.py → out/fast_alpha_overlay.txt. Written before any run.
Related, already in the ledger: limit entries at a better price on the 10:00 trade FAIL ("limits miss the days that run"). This is a
different mechanism (a market entry delayed until one counter bar), and it is also applied to exits.

## Rules (the note's)
Data: cache_filled 1-minute NQ and ES, RTH 09:30-15:59, sessions ≥ 350 bars. 5-minute bars on the clock (09:30-09:34, …).
BASE: bands = session open ± 0.5 × ATR(14) (Wilder, daily RTH bars, through yesterday). Decisions only on the close of the minute ending
at HH:00 / :15 / :30 / :45, from 09:45 to 15:45: flat and close > upper band → long; close < lower band → short. In a position: if the
close at a decision time is back at or through the session open → close it (re-entry allowed at later decision times). Flat at 15:59.
OVERLAY: an entry signal is not executed at once; it is executed at the close of the first later 5-minute bar whose return is against
the trade (a down bar for a long). An exit signal (open level reached) is executed at the close of the first later 5-minute bar whose
return is in the trade's favour. The end-of-day exit is unchanged. Not specified by the note, fixed here: a pending entry stays pending
until its counter bar or the end of the day (then no trade); while an entry is pending no new signal is taken; a pending exit that never
gets its bar leaves at the 15:59 close.
Size 1 contract, fixed. Cost $5 per position (NQ 0.25 pt, ES 0.10 pt), bp of the entry.

## Judged
Net bp per session, BASE and OVERLAY, paired by session; 2010-19, 2020-26, 2025-26; NQ primary, ES confirmation.
PASS (the overlay helps): OVERLAY − BASE per session > 0 on NQ in all three periods, paired t ≥ 2.5 over 2010-26, and > 0 on ES over
2010-26. Reported, no bar: BASE alone against "follow the open at 10:00"; share of signals that never get a counter bar and what those
days earned in BASE; the raw streak statistic on NQ (mean next 5-minute return after N = 1…4 consecutive up / down bars, gross bp).
If it passes: the natural use is the cascade / gap-retest entry, which would need its own pre-registered test on those trades.
