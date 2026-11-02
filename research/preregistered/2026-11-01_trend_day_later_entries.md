# High-win-rate trades on the 10:00 straight-path day, at later times (2026-11-01, fixed before the run)

Founder: "find more high WR trades" → "keep mining NQ". The 10:00 pair proves a straight morning is a trend day; these trade the same
days later on. Day filter S10: |10:00 price − 09:30 open| / 09:30-10:00 range ≥ 0.55; trend direction = side of the open at 10:00.
NQ 1m 2010-07 → 2024-12 (2025-26 sealed), ES confirm, one trade a day, flat 15:55, readiness v1 at the live 3.5-pt cost.

1. td_afternoon — at 14:00 / 15:00, price still on the trend side of the open AND VWAP → with the trend; stop 0.25 / 0.5 ATR,
   target 0.1 / 0.2 ATR (wide stop, small target = high win rate if the drift into the close is real).
2. td_vwap_pb — 10:30-13:00 on 5m bars, a bar touches VWAP (within 0.05 ATR) and closes back on the trend side → with the trend;
   stop 0.25 ATR, target 0.5 / 1R.

10 variants. Counts only if RESEARCH-READY with the sealed holdout positive; then checked for overlap with the 10:00 trade.

## Results (appended after the run)
Both FAIL. td_afternoon: walk-forward PF 0.91, t −0.9, 3/12 years positive, win 57 %, holdout PF 0.61 — no drift into the close
on trend days. td_vwap_pb: PF 0.90, t −0.9, win 55 %, holdout PF 1.30 on 98 (noise). The trend day's edge is spent by the 10:00
entry; later entries on the same day do not carry it.
