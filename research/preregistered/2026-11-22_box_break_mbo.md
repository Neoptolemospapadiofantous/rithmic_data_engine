# The raw order book at the break of a 20+ minute box (pre-registered 2026-11-22, before the run)

Founder: "do both, run all the open tests too". Backlog items #6 (large lots), #7 (offers pulled vs refreshed), #43 (absorption).
Closed neighbours: per-minute delta / relative volume / book imbalance / cancel-to-add at the same breaks (batch 1, today: FAIL);
the book at small-box breaks (2026-11-20: 0 of 6); large prints and icebergs (2026-11-10); 49 inside-candle features on flags.

Events: every break of a 20+ box (2026-11-19 definition: band 0.20 × ATR14, a 1-minute close outside), NQ RTH,
2023-03-01 → 2026-03-18 (order-by-order days). Outcome: the move over the 30 minutes after the break bar's close in the
break's direction, in ATR. Groups: 2023 | 2024 | 2025-26.
Programs: research/programs/box_break_mbo.py (export, analyse) + box_break_mbo.cpp (one pass over the Databento MBO months).

## Reads (all measured no later than the break bar's close; "far side" = offers for an up-break, bids for a down-break)
- M1 LARGE-LOT SHARE: of the aggressor volume in the break's direction during the break bar, the share from aggressor events
  of ≥ 10 contracts (event = trade records with the same timestamp and side).
- M2 PULLED SHARE: far-side resting size at the edge and the 3 ticks beyond it, from 60 s before the break bar to its close:
  cancelled ÷ (cancelled + filled).
- M3 REFILL RATIO: new far-side orders added at those 4 levels in the same window ÷ contracts filled there.
- M4 ABSORPTION BEFORE THE BREAK: contracts traded within 1 tick of the edge in the 10 minutes before the break bar ÷ the
  same minute's mean 1-minute volume over the prior 20 sessions.

## Pass
For a read: top tercile − bottom tercile of the outcome (terciles within the group) has the same sign in all three groups
with |t| ≥ 2 in each. 4 reads, either direction → ≈ 0.1 false PASS by chance. A PASS is a candidate for a forward record,
not a rule. If any read passes, the same read on flag breakouts is the next pre-registration. No other reads, levels or
windows after this run.
