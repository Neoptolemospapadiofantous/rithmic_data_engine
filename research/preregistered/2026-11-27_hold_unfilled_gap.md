# The 10:00 trade on the side of an unfilled gap — one read, an unseen market, and what it would do to the plan (pre-registered 2026-11-27, before the run)

Founder 2026-11-27: "test the unfilled gap on the 10:00 trade".
**Seen (this is a lead from `2026-11-27_straight_at_entry_battery`, so NQ and ES cannot confirm it):** kept − rest on NQ +0.38 / +0.57 / +0.65 R
(2010-19 / 2020-26 / last 2 years; p 0.088 and 0.049 before the seven-measure correction), on ES +0.09 / +0.45 R (p 0.129).
**Not seen for this read: RTY** — the same 10:00 rule on RTY (out/hold_xmkt/reports/hold_rty.wf_trades.csv, 198 trades 2018-08 → 2026-11; that
trade itself FAILED edge_lab on RTY, t 0.82, so RTY is a weak but honest second market).

## The read (unchanged from the battery)
G = the morning gap (09:30 open vs the prior 16:00 close) is on the trade's side AND the prior close has not traded between 09:30 and 09:59.
kept = G, rest = everything else. R = (gross points − cost) / stop distance (cost NQ 0.25, ES 0.10, RTY 0.20 pt).

## A — confirmation on RTY (the verdict)
RTY 1-minute bars from Databento RTY.c.0 (rty_1m, converted to the ET clock). CONFIRMED needs all:
1. ≥ 30 kept and ≥ 30 rest RTY trades. 2. kept − rest > 0 over all RTY trades AND in both halves of the list (split at its median date).
3. Two-sided random-drop p (5,000 draws, seed 20261127) ≤ 0.10.
Else NOT CONFIRMED: the lead stays a forward watch.

## B — what the lead is made of (NQ and ES, descriptive, no verdict)
Three classes of 10:00 trade: gap on the side and UNFILLED · gap on the side but FILLED · AGAINST the gap — trades, mean R and win rate per
period; the lead year by year (kept − rest sign, NQ); the same with a minimum gap of 0.1 ATR.

## C — what it would do to the plan (NQ, descriptive, no verdict)
The Lucid Pro pipeline of `2026-11-27_es_hold_in_funded_book` (1 tick, fee $103.20), funded book flags 1 + cascade 1 + weak-day 1 + the
10:00 trade at: 1 MNQ always (BASE) · 1 MNQ only on G days (SKIP) · 2 MNQ on G days, 1 otherwise (TILT) · 2 MNQ always (the earlier E2).

## D — the forward test (registered here; it is the only thing that can confirm the lead on NQ)
From 2026-11-30, every 10:00 signal of the dry books m10so_t1 / m10so_hold is tagged G or not-G at 10:00 by the same definition from
bars_1m (no change to what they trade). Judged at 40 tagged trades with ≥ 12 on each side: CONFIRMED if kept − rest > 0 and the
one-sided random-drop p ≤ 0.10. No config change before that.

Program research/programs/hold_unfilled_gap.py → out/hold_unfilled_gap.txt. One run.
